# CTRL-1 | 20261229-095336-BOSZM-LOCAL-PRESENTATION-INSTALL-01

## Baseline
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: ca754a5a906d536359dffa29fa4a4a492c6875f5.
- Git root: /data/data/com.termux/files/home/teen-repo-1.
- Source root: /data/data/com.termux/files/home/teen-repo-1/BoszM.

## Approval and scope
- Approval: Bosz approved APK installation and runtime launch check.
- Rebuild production APK from current source using tools/BoszMbuild.
- Verify APK alignment, signature and package metadata through the runner.
- Install/update with adb install -r only after successful build and APK verification.
- No permission grant, UI automation, source-code modification or dependency installation.

## Command
- bash "/data/data/com.termux/files/home/teen-repo-1/BoszM/tools/BoszMbuild" --project "/data/data/com.termux/files/home/teen-repo-1/BoszM/android" --install

## Files and storage
- Source files: no application source mutation.
- History: /data/data/com.termux/files/home/teen-repo-1/BoszM/artifacts/command-history/20261229-095336-BOSZM-LOCAL-PRESENTATION-INSTALL-01.md.
- Temporary output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-095336-BOSZM-LOCAL-PRESENTATION-INSTALL-01.
- Backup: NOT_REQUIRED.

## Execution status
- BUILD_AND_INSTALL_COMMAND_PASS
- Runner exit: 0
- Full output: /data/data/com.termux/files/home/None/tmp/BoszM/20261229-095336-BOSZM-LOCAL-PRESENTATION-INSTALL-01/install-runner.output
