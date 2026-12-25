# IT Desk verified installers

## Cài đặt và nâng cấp 0.10.29

[Bộ cài Windows Server và Ubuntu](https://github.com/Thienplayboy/itdesk-updates/releases/tag/v0.10.29) · [Kiểm thử native](https://github.com/Thienplayboy/itdesk/actions/runs/51794008562)

Chín nhóm nghiệm thu native/platform đều đạt. GitHub không khởi động job tổng hợp
cuối vì hạn mức/thanh toán tài khoản; các gói staging đã nghiệm thu được tổng hợp
bằng CLI local và đối chiếu mã nguồn, phiên chạy, checksum và VERSION. Xem
`release-provenance.json` trong bản phát hành để biết cách hoàn tất thực tế.

Kho tải mở tạm đến khi người vận hành ở công ty xác nhận cài xong; mã nguồn vẫn riêng tư.
Không cần đăng nhập GitHub trong thời gian mở tải. Dịch vụ tự chạy sau cài đặt,
tự khởi động cùng hệ điều hành và có cơ chế phục hồi. Cài đè hợp lệ giữ cấu hình/database.

### Ubuntu x64: một dòng lệnh

Chạy trong SSH/Terminal trên chính máy chủ. Tài khoản thường có thể được hỏi mật khẩu sudo của Ubuntu:

```bash
f=$(mktemp) && curl -fsSL --proto "=https" https://github.com/Thienplayboy/itdesk-updates/releases/download/v0.10.29/install.sh -o "$f" && echo "f5c2d4b8f10def402dd17a8e2b36c700a8d5e468890a4ffe7d07cdbbc3b05f91  $f" | sha256sum -c - && sudo bash "$f"
```

### Windows Server x64: một dòng lệnh

Mở PowerShell bằng **Run as administrator**, dán toàn bộ dòng sau rồi Enter; không cần chuyển thư mục:

```powershell
& { $ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Open PowerShell with Run as administrator.' }; $env:PSModulePath="$PSHOME\Modules;$env:SystemRoot\System32\WindowsPowerShell\v1.0\Modules;$env:ProgramFiles\WindowsPowerShell\Modules"; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $d=Join-Path ([Environment]::GetFolderPath('CommonApplicationData')) ('ITDesk-Setup-'+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $d | Out-Null; & "$env:SystemRoot\System32\icacls.exe" $d /inheritance:r /grant:r '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' | Out-Null; if ($LASTEXITCODE) { throw 'Cannot protect installer directory.' }; $z=Join-Path $d 'setup.zip'; Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/Thienplayboy/itdesk-updates/releases/download/v0.10.29/itdesk-0.10.29-windows-server-x86_64-setup.zip' -OutFile $z; if ((Get-FileHash -LiteralPath $z -Algorithm SHA256).Hash -ne '406364bc50a9760045c2b58196997e9538d7cea002928e36f15d80cb210a2469') { throw 'Installer SHA-256 mismatch.' }; Expand-Archive -LiteralPath $z -DestinationPath $d; $p=@(Get-ChildItem -LiteralPath $d -Directory -Filter 'itdesk-windows-x64-*'); if ($p.Count -ne 1) { throw 'Installer folder not found.' }; & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File (Join-Path $p[0].FullName 'install.ps1') -InstallRoot C:\ITDesk; if ($LASTEXITCODE) { throw 'IT Desk installation failed; read the error above.' } }
```

Hai lệnh ghim bản 0.10.29 và kiểm SHA-256 trước khi cài. Dùng bộ cài đầy đủ một lần
cho máy 0.10.9/0.10.10 để thêm lõi và cơ chế cập nhật mới. Không xóa thư mục dữ liệu
để cài lại. Ubuntu cần x86_64, Ubuntu20.04+, glibc2.31+ và systemd; Windows Server2022
và Ubuntu24.04 đã được thử native. Không suy diễn đã kiểm mọi phần cứng hoặc kernel.

### Remote cùng bộ cài Agent Windows

Cập nhật server lên 0.10.29 trước, sau đó **Cập nhật Agent** một lần trên máy đang online.
Máy cài mới nhận Remote cùng bộ cài và tự kết nối nền; không cần gửi lệnh cài Remote riêng.
Phiên xem hoặc điều khiển vẫn do người có quyền chủ động kết nối.

Bản 0.10.29 sửa tự cấu hình Remote qua HTTPS proxy và SNI, giữ định danh máy sau khởi động lại. Đã thử trên máy ảo; vẫn cần kiểm tra máy trạm và đường mạng thực tế tại công ty.

### Hỗ trợ máy trạm Windows

Cập nhật server trước, sau đó **Cập nhật Agent** một lần lên 0.10.29. Vào
**Máy trạm → Chi tiết → Hỗ trợ**, chọn đúng phiên người dùng để nhắn tin hai chiều,
gửi thông báo cần xác nhận, đổi hình nền hoặc khóa màn hình Windows. Khóa chuột/bàn
phím tạm thời cần phiên Remote điều khiển đang kết nối, tối đa 120 giây và tự nhả
khi mất phiên; Ctrl+Alt+Shift+F12 tại máy trạm là tổ hợp khôi phục khẩn cấp.

Quản trị viên có thể bật/tắt và đặt lại mật khẩu tài khoản Windows cục bộ đủ điều
kiện qua HTTPS. Tắt tài khoản không tự đăng xuất phiên đang dùng. Không áp dụng
đặt lại mật khẩu AD/Entra. Bộ cài đã qua kiểm thử trên máy Windows dùng riêng cho
CI; bàn phím/chuột vật lý và thao tác qua viewer trên máy công ty vẫn cần nghiệm thu
tại chỗ. Phát hành không tự cài lên máy công ty.

### Cập nhật và HTTPS

Từ 0.10.11, **Cài đặt → Cập nhật hệ thống** đọc phiên bản/ghi chú từ kênh metadata
công khai, không cần token. Kiểm tra nền mỗi 5 phút, không tự cài. Khi cửa sổ tải đóng,
thông tin phiên bản vẫn còn; nhà phát hành mở lại khi có đợt nâng cấp tiếp theo.

Cài mới dùng tài khoản khởi tạo admin/admin; đổi mật khẩu sau đăng nhập. Cài đè giữ
tài khoản hiện có. Camera trực tiếp trên điện thoại cần HTTPS được tin cậy; IP LAN
HTTP dùng chụp/chọn ảnh. WoL/WoWLAN cần card mạng, firmware và nguồn chờ hỗ trợ.

Packages retain third-party licence notices. No application source, runtime data or credentials are stored in this distribution repository.
