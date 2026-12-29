# CTRL-1 | 20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01

- Timestamp: 2026-12-29T17:26:48+07:00.
- Objective: làm rõ offset của LocalDocumentReadChunk.
- Repository: yosecam80-del/teen-repo-1.
- Branch: main.
- Cloud baseline: 35eb793e562e4735610550c691645134b52992a9.
- Approved scope: sửa LocalDocumentPort.kt, cập nhật Progress.md, tạo record continuation.
- Continues: 20261229-171243-BOSZM-DOMAIN-DOCUMENT-CONTRACT-01.md.
- Previous execution: PASS theo output Bosz cung cấp.
- Previous compile/build: NOT VERIFIED.
- Files touched:
  - android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt
  - Progress.md
  - artifacts/command-history/20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01.md
- Backup: NOT_REQUIRED; chỉ sửa các file Git theo dõi.
- Temporary output: None/tmp/BoszM/20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01.
- Dependencies added: NONE.
- Tests added: NONE.
- State: GENERATED until Bosz returns execution output.

## Exact mutation payload

```bash
DOMAIN_TMP="$(mktemp "$(dirname "/data/data/com.termux/files/home/teen-repo-1/BoszM/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt")/.LocalDocumentPort.kt.XXXXXX")"

sed \
  -e 's/totalBytesRead là tổng số byte đã đọc trong session tuần tự\./startPositionBytes là vị trí byte tuyệt đối của byte đầu tiên trong chunk./' \
  -e 's/readNext đọc tuần tự và cập nhật totalBytesRead\./readNext trả về startPositionBytes tương ứng với cursor tuần tự trước khi đọc chunk./' \
  -e 's/readAt đọc theo vị trí độc lập, không thay đổi cursor tuần tự\./readAt trả về startPositionBytes bằng vị trí tuyệt đối được yêu cầu và không thay đổi cursor tuần tự./' \
  -e 's/totalBytesRead/startPositionBytes/g' \
  "/data/data/com.termux/files/home/teen-repo-1/BoszM/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt" > "/data/data/com.termux/files/home/teen-repo-1/BoszM/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/.LocalDocumentPort.kt.4eGo2j"

mv -f "/data/data/com.termux/files/home/teen-repo-1/BoszM/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/.LocalDocumentPort.kt.4eGo2j" "/data/data/com.termux/files/home/teen-repo-1/BoszM/android/core/domain/src/main/kotlin/com/boszm/core/domain/storage/LocalDocumentPort.kt"

PROGRESS_TMP="$(mktemp "/data/data/com.termux/files/home/teen-repo-1/BoszM/.Progress.md.XXXXXX")"
cat "/data/data/com.termux/files/home/teen-repo-1/BoszM/Progress.md" > "/data/data/com.termux/files/home/teen-repo-1/BoszM/.Progress.md.YuWzOG"
cat >> "/data/data/com.termux/files/home/teen-repo-1/BoszM/.Progress.md.YuWzOG" <<'PROGRESS_ENTRY'
[Progress entry generated with session ID 20261229-172648-BOSZM-DOMAIN-OFFSET-FIX-01]
PROGRESS_ENTRY
mv -f "/data/data/com.termux/files/home/teen-repo-1/BoszM/.Progress.md.YuWzOG" "/data/data/com.termux/files/home/teen-repo-1/BoszM/Progress.md"
```

## Execution boundary

- Không build hoặc compile trong phiên này.
- Không sửa Application, adapter, UI hoặc dependency.
- Không thay đổi nội dung bản ghi CTRL-1 cũ.
- Chờ output Termux để xác nhận PASS/FAIL.
