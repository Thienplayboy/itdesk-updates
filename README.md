# IT Desk verified installers

## Cài đặt và nâng cấp 0.10.27

[Bộ cài Windows Server và Ubuntu](https://github.com/Thienplayboy/itdesk-updates/releases/tag/v0.10.27) · [Kiểm thử native](https://github.com/Thienplayboy/itdesk/actions/runs/51546773488)

Kho tải mở tạm đến khi người vận hành ở công ty xác nhận cài xong; mã nguồn vẫn riêng tư.
Không cần đăng nhập GitHub trong thời gian mở tải. Dịch vụ tự chạy sau cài đặt,
tự khởi động cùng hệ điều hành và có cơ chế phục hồi. Cài đè hợp lệ giữ cấu hình/database.

### Ubuntu x64: một dòng lệnh

Chạy trong SSH/Terminal trên chính máy chủ. Tài khoản thường có thể được hỏi mật khẩu sudo của Ubuntu:

```bash
f=$(mktemp) && curl -fsSL --proto "=https" https://github.com/Thienplayboy/itdesk-updates/releases/download/v0.10.27/install.sh -o "$f" && echo "89a40a10cbdd69e023d9a3c41774e6327a5226d782073a54bf03d51bb11bee40  $f" | sha256sum -c - && sudo bash "$f"
```

### Windows Server x64: một dòng lệnh

Mở PowerShell bằng **Run as administrator**, dán toàn bộ dòng sau rồi Enter; không cần chuyển thư mục:

```powershell
& { $ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Open PowerShell with Run as administrator.' }; $env:PSModulePath="$PSHOME\Modules;$env:SystemRoot\System32\WindowsPowerShell\v1.0\Modules;$env:ProgramFiles\WindowsPowerShell\Modules"; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; $d=Join-Path ([Environment]::GetFolderPath('CommonApplicationData')) ('ITDesk-Setup-'+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $d | Out-Null; & "$env:SystemRoot\System32\icacls.exe" $d /inheritance:r /grant:r '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' | Out-Null; if ($LASTEXITCODE) { throw 'Cannot protect installer directory.' }; $z=Join-Path $d 'setup.zip'; Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/Thienplayboy/itdesk-updates/releases/download/v0.10.27/itdesk-0.10.27-windows-server-x86_64-setup.zip' -OutFile $z; if ((Get-FileHash -LiteralPath $z -Algorithm SHA256).Hash -ne '364af6b4f11889d95615ad48963ce39eb4fc559b472b130aaeba11fcd0eb188b') { throw 'Installer SHA-256 mismatch.' }; Expand-Archive -LiteralPath $z -DestinationPath $d; $p=@(Get-ChildItem -LiteralPath $d -Directory -Filter 'itdesk-windows-x64-*'); if ($p.Count -ne 1) { throw 'Installer folder not found.' }; & "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File (Join-Path $p[0].FullName 'install.ps1') -InstallRoot C:\ITDesk; if ($LASTEXITCODE) { throw 'IT Desk installation failed; read the error above.' } }
```

Hai lệnh ghim bản 0.10.27 và kiểm SHA-256 trước khi cài. Dùng bộ cài đầy đủ một lần
cho máy 0.10.9/0.10.10 để thêm lõi và cơ chế cập nhật mới. Không xóa thư mục dữ liệu
để cài lại. Ubuntu cần x86_64, Ubuntu20.04+, glibc2.31+ và systemd; Windows Server2022
và Ubuntu24.04 đã được thử native. Không suy diễn đã kiểm mọi phần cứng hoặc kernel.

### Remote cùng bộ cài Agent Windows

Cập nhật server lên 0.10.27 trước, sau đó **Cập nhật Agent** một lần trên máy đang online.
Máy cài mới nhận Remote cùng bộ cài và tự kết nối nền; không cần gửi lệnh cài Remote riêng.
Phiên xem hoặc điều khiển vẫn do người có quyền chủ động kết nối.

Bản 0.10.27 sửa tự cấu hình Remote qua HTTPS proxy và SNI, giữ định danh máy sau khởi động lại. Đã thử trên máy ảo; vẫn cần kiểm tra máy trạm và đường mạng thực tế tại công ty.

### Cập nhật và HTTPS

Từ 0.10.11, **Cài đặt → Cập nhật hệ thống** đọc phiên bản/ghi chú từ kênh metadata
công khai, không cần token. Kiểm tra nền mỗi 5 phút, không tự cài. Khi cửa sổ tải đóng,
thông tin phiên bản vẫn còn; nhà phát hành mở lại khi có đợt nâng cấp tiếp theo.

Cài mới dùng tài khoản khởi tạo admin/admin; đổi mật khẩu sau đăng nhập. Cài đè giữ
tài khoản hiện có. Camera trực tiếp trên điện thoại cần HTTPS được tin cậy; IP LAN
HTTP dùng chụp/chọn ảnh. WoL/WoWLAN cần card mạng, firmware và nguồn chờ hỗ trợ.

Packages retain third-party licence notices. No application source, runtime data or credentials are stored in this distribution repository.
