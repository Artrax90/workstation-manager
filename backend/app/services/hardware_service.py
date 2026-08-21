from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone
import json

from app.models.device import Device
from app.models.hardware import HardwareSnapshot, HardwareChange
from app.services.audit_service import record_audit_log

async def process_hardware_inventory(
    db: AsyncSession,
    device: Device,
    raw_data: Dict[str, Any],
    source: str = "AGENT"
) -> Tuple[HardwareSnapshot, List[HardwareChange]]:
    """Process incoming hardware inventory snapshot and detect configuration drift against baseline."""
    
    # 1. Parse high-level summaries
    cpu_info = raw_data.get("cpu", {})
    cpu_summary = cpu_info.get("model", "Unknown CPU")
    
    ram_info = raw_data.get("ram", {})
    ram_total_gb = float(ram_info.get("total_gb", 0.0))
    ram_modules = ram_info.get("modules", [])
    
    gpu_list = raw_data.get("gpus", [])
    gpu_summary = ", ".join([g.get("model", "GPU") for g in gpu_list]) if gpu_list else "Integrated Graphics"
    
    disks_list = raw_data.get("disks", [])
    storage_summary = ", ".join([f"{d.get('size_gb', 0)}GB {d.get('model', 'Disk')}" for d in disks_list]) if disks_list else "Unknown Storage"
    
    mb_info = raw_data.get("motherboard", {})
    mb_summary = f"{mb_info.get('manufacturer', '')} {mb_info.get('product', '')}".strip() or "Standard Motherboard"
    
    bios_info = raw_data.get("bios", {})
    bios_version = bios_info.get("version", "1.0")

    # 2. Check for existing baseline snapshot
    query = select(HardwareSnapshot).where(
        HardwareSnapshot.device_id == device.id,
        HardwareSnapshot.is_baseline == True
    ).order_by(HardwareSnapshot.created_at.desc())
    
    result = await db.execute(query)
    baseline = result.scalars().first()

    # 3. Create current snapshot
    current_snapshot = HardwareSnapshot(
        device_id=device.id,
        is_baseline=False if baseline else True, # First snapshot is baseline by default
        cpu_summary=cpu_summary,
        ram_total_gb=ram_total_gb,
        gpu_summary=gpu_summary,
        storage_summary=storage_summary,
        motherboard_summary=mb_summary,
        bios_version=bios_version,
        raw_components=raw_data,
        collected_at=datetime.now(timezone.utc)
    )
    db.add(current_snapshot)
    await db.flush()

    detected_changes: List[HardwareChange] = []

    # 4. If baseline exists, run granular comparison
    if baseline:
        b_raw = baseline.raw_components or {}
        
        # --- RAM Check ---
        b_ram_total = baseline.ram_total_gb
        if abs(ram_total_gb - b_ram_total) > 0.5:
            severity = "CRITICAL" if ram_total_gb < b_ram_total else "WARNING"
            chg_type = "CAPACITY_DECREASE" if ram_total_gb < b_ram_total else "CAPACITY_INCREASE"
            chg = HardwareChange(
                device_id=device.id,
                component_type="RAM",
                change_type=chg_type,
                old_value=f"{int(b_ram_total)} GB",
                new_value=f"{int(ram_total_gb)} GB",
                severity=severity,
                details={"baseline_modules": b_raw.get("ram", {}).get("modules", []), "current_modules": ram_modules}
            )
            detected_changes.append(chg)
            db.add(chg)

        # --- CPU Check ---
        b_cpu = baseline.cpu_summary or ""
        if cpu_summary and b_cpu and cpu_summary != b_cpu:
            chg = HardwareChange(
                device_id=device.id,
                component_type="CPU",
                change_type="MODIFIED",
                old_value=b_cpu,
                new_value=cpu_summary,
                severity="CRITICAL",
                details={"old": b_raw.get("cpu"), "new": cpu_info}
            )
            detected_changes.append(chg)
            db.add(chg)

        # --- GPU Check ---
        b_gpu = baseline.gpu_summary or ""
        if gpu_summary != b_gpu:
            chg = HardwareChange(
                device_id=device.id,
                component_type="GPU",
                change_type="MODIFIED",
                old_value=b_gpu,
                new_value=gpu_summary,
                severity="CRITICAL",
                details={"old": b_raw.get("gpus"), "new": gpu_list}
            )
            detected_changes.append(chg)
            db.add(chg)

        # --- Disks Check ---
        b_disks = b_raw.get("disks", [])
        b_disk_serials = {d.get("serial") for d in b_disks if d.get("serial")}
        c_disk_serials = {d.get("serial") for d in disks_list if d.get("serial")}
        
        if b_disk_serials and c_disk_serials != b_disk_serials:
            missing_serials = b_disk_serials - c_disk_serials
            severity = "CRITICAL" if missing_serials else "WARNING"
            chg = HardwareChange(
                device_id=device.id,
                component_type="Storage",
                change_type="MODIFIED",
                old_value=baseline.storage_summary,
                new_value=storage_summary,
                severity=severity,
                details={"old_disks": b_disks, "current_disks": disks_list, "missing_serials": list(missing_serials)}
            )
            detected_changes.append(chg)
            db.add(chg)

        # --- Motherboard Check ---
        b_mb = baseline.motherboard_summary or ""
        if mb_summary != b_mb:
            chg = HardwareChange(
                device_id=device.id,
                component_type="Motherboard",
                change_type="MODIFIED",
                old_value=b_mb,
                new_value=mb_summary,
                severity="CRITICAL",
                details={"old": b_raw.get("motherboard"), "new": mb_info}
            )
            detected_changes.append(chg)
            db.add(chg)

        # --- BIOS Check ---
        b_bios = baseline.bios_version or ""
        if bios_version and b_bios and bios_version != b_bios:
            chg = HardwareChange(
                device_id=device.id,
                component_type="BIOS",
                change_type="MODIFIED",
                old_value=f"v{b_bios}",
                new_value=f"v{bios_version}",
                severity="INFO",
                details={"old": b_raw.get("bios"), "new": bios_info}
            )
            detected_changes.append(chg)
            db.add(chg)

    await db.commit()
    await db.refresh(current_snapshot)

    # Log changes to audit trail
    for chg in detected_changes:
        await record_audit_log(
            db=db,
            action="HARDWARE_CHANGE_DETECTED",
            target=device.name,
            target_type="DEVICE",
            user="SYSTEM",
            source=source,
            result="Success",
            details=f"{chg.component_type} changed from '{chg.old_value}' to '{chg.new_value}' [{chg.severity}]",
            metadata={"device_id": device.id, "change_id": chg.id, "severity": chg.severity}
        )

    return current_snapshot, detected_changes

async def accept_as_baseline(db: AsyncSession, device_id: str, accepted_by: str) -> bool:
    """Promotes the most recent hardware snapshot to baseline and resolves open hardware changes."""
    # 1. Reset old baselines
    await db.execute(
        update(HardwareSnapshot)
        .where(HardwareSnapshot.device_id == device_id)
        .values(is_baseline=False)
    )

    # 2. Find latest snapshot
    query = select(HardwareSnapshot).where(
        HardwareSnapshot.device_id == device_id
    ).order_by(HardwareSnapshot.collected_at.desc())
    result = await db.execute(query)
    latest_snapshot = result.scalars().first()
    
    if not latest_snapshot:
        return False
        
    latest_snapshot.is_baseline = True

    # 3. Mark open changes as accepted
    await db.execute(
        update(HardwareChange)
        .where(
            HardwareChange.device_id == device_id,
            HardwareChange.status == "OPEN"
        )
        .values(
            status="ACCEPTED_BASELINE",
            accepted_by=accepted_by,
            accepted_at=datetime.now(timezone.utc)
        )
    )
    
    await db.commit()

    # Log audit
    await record_audit_log(
        db=db,
        action="HARDWARE_BASELINE_ACCEPTED",
        target=device_id,
        target_type="DEVICE",
        user=accepted_by,
        source="WEB",
        result="Success",
        details="Current hardware configuration accepted as new baseline."
    )

    return True
