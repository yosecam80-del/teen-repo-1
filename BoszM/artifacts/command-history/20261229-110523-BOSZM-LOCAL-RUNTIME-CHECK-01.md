# CTRL-1 | 20261229-110523-BOSZM-LOCAL-RUNTIME-CHECK-01

## Baseline
- Repository: yosecam80-del/teen-repo-1
- Branch: main
- Cloud baseline: 817928745b4d70cc0947c84cf620c144c843b265

## Scope
- Chốt Home và popup menu Tệp LOCAL theo xác nhận Bosz.
- Đọc AppOps, liệt kê shared storage trong shell context, mở ứng dụng.
- Không cấp quyền, không thay đổi application source, không cài dependency.

## Exact executed probe function
```bash
runtime_probe () 
{ 
    printf '\n--- AppOps MANAGE_EXTERNAL_STORAGE ---\n';
    adb shell cmd appops get com.boszm MANAGE_EXTERNAL_STORAGE;
    printf '\n--- Device shared-storage listing (shell context only) ---\n';
    adb shell ls -la /storage/emulated/0;
    printf '\n--- Launch BOSZM ---\n';
    adb shell am start -n com.boszm/.app.MainActivity
}

```

## Results
- Probe exit: 0
- AppOps: UNKNOWN
- App launch: PASS
- App-side filesystem browsing: NOT VERIFIED
- Progress: BoszM/Progress.md
- Runtime log: None/tmp/BoszM/20261229-110523-BOSZM-LOCAL-RUNTIME-CHECK-01/runtime-probe.log
- Backup: NOT_REQUIRED_TRACKED_FILES
