# Cabal Probe — giai đoạn 1

Công cụ Windows x64 kiểm tra ảnh và một click tùy chọn. Không đọc bộ nhớ game, tiêm DLL hay can thiệp bảo vệ. Chưa có engine dungeon hay GUI quản lý.

## Tiếp tục trên máy Windows khác

Cài Git for Windows và Python 3.11 x64 có Python Launcher. Dùng PowerShell tại thư mục cha muốn lưu dự án. Nếu kho yêu cầu đăng nhập, dùng tài khoản GitHub có quyền truy cập. Không đưa token vào URL.

```powershell
git --version
py -3.11 --version
git clone https://github.com/Sontome/AutoCabalDungeon.git
cd AutoCabalDungeon
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-win311.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe smoke.py
```

Nếu không có lệnh py, dùng python -m venv .venv sau khi xác nhận python --version là 3.11. Không cần kích hoạt môi trường. Trong IDE chọn .venv\Scripts\python.exe làm interpreter. constraints-win311.txt ghi các phiên bản đã thử trên Windows x64. Chạy lệnh từ thư mục chứa README.md.

Kỳ vọng 8 test đạt, smoke.py in tọa độ vùng mẫu và điểm khớp rồi tự đóng. Để cửa sổ mẫu hiện đầy đủ trên desktop đang mở khóa. Nếu không thấy cửa sổ hoặc ảnh đen, kiểm tra phiên desktop và ứng dụng che màn hình. Dùng opencv-python có giao diện, tránh cài đồng thời bản headless.

### Điểm tiếp tục của giai đoạn 1

- Trên máy đầu tiên, Cabal Dynasty EP39 chạy ở 1280 × 720. Dry-run khớp cổng với điểm 0,9309. Lần chọn mặt đất đạt 0,9999 nhưng SetCursorPos thất bại trước SendInput. Chưa xác minh click thật hoặc di chuyển. Bản hiện tại đã bổ sung mã lỗi nếu Windows cung cấp. Chưa biết nguyên nhân.
- Trên máy mới, chạy dry-run trước rồi thử --ground theo hướng dẫn cuối trang. Chọn lại cửa sổ và cắt lại template. Không dùng số thứ tự cửa sổ hay tọa độ từ máy cũ. .venv và artifacts chỉ lưu cục bộ. Muốn dùng lại ảnh, chuyển riêng template.png và kiểm tra bằng --template trước.
- Nếu SetCursorPos thất bại, ghi lại toàn bộ dòng lỗi, phiên bản Windows, tỷ lệ hiển thị, độ phân giải và chế độ cửa sổ. Nếu không có mã lỗi thì chưa đủ dữ liệu kết luận. Thử riêng --test-click với con trỏ đặt thủ công và xác nhận mới. Không tự động thử lại hay vô hiệu hóa bảo vệ.
- Nếu đã gửi click, kiểm tra trực tiếp nhân vật có di chuyển tới điểm chọn hay không. Ghi kết quả quan sát cùng tên thư mục ảnh. Chỉ chuyển sang giai đoạn 2 sau khi xác minh tương tác ổn định và có route, keybind, điều kiện do người chơi cung cấp. GUI quản lý thuộc giai đoạn 3.

## Chạy thử trong PowerShell

Chạy mặc định không gửi input

```powershell
.\.venv\Scripts\python.exe -m probe
```

1. Mở game dạng cửa sổ hoặc borderless. Để toàn bộ vùng game trên màn hình, không che bằng cửa sổ hay overlay khác. MSS chụp pixel đang hiển thị trong vùng client, kể cả vật che. Ảnh có thể chứa thông tin cá nhân.
2. Nhập số cửa sổ theo tiêu đề và HWND. Mỗi lần terminal báo chuyển sang game, dùng Alt+Tab trong 15 giây. Giữ focus và vị trí cửa sổ trong lúc chụp. Chọn cảnh có chuyển động nhẹ nhưng mục tiêu đứng yên.
3. Kéo vùng có chi tiết đặc trưng trên ảnh Crop, Enter để lưu hoặc C để hủy. Chuyển lại game để thử trên ảnh mới. Có thể bỏ qua bước cắt bằng cách truyền đường dẫn PNG đã lưu.
4. Xem Match và điểm trong terminal. Xanh khi điểm từ 0,92 và cách điểm thứ hai ít nhất 0,06 sau khi loại các vị trí gần đỉnh. Đỏ thì dừng. Enter đóng, Esc hủy. Điểm tương quan không phải xác suất. Giữ nguyên tỉ lệ UI và độ phân giải.
5. Mỗi lần chạy có thư mục riêng trong artifacts. screen.png là ảnh đầu tiên qua kiểm tra, template.png là vùng cắt mới, match.png là kết quả. Ảnh quá tối hoặc 4 mẫu cách nhau 350 ms giống hệt nhau sẽ bị từ chối. Cảnh tĩnh có thể bị báo nhầm và chuyển động của overlay có thể che lỗi treo.

## Chỉ khi muốn thử click thật

Thay đường dẫn bằng file của bạn. Chọn mục tiêu vô hại có thay đổi dễ quan sát.

```powershell
.\.venv\Scripts\python.exe -m probe --template ".\artifacts\THU_MUC_LAN_CHAY\template.png" --test-click
```

Bỏ --test-click để chỉ kiểm tra lại ảnh. Sau khi xem vùng xanh, quay về terminal và gõ chính xác CLICK rồi Enter để xác nhận một click trái. Chuyển lại game, đặt con trỏ trong vùng vừa nhận diện trong vòng 4 giây và giữ yên tới khi thấy phản hồi. Tool không di chuyển chuột. Nếu hover làm đổi hình hoặc mục tiêu di chuyển, tool có thể hủy. Không thử lại tự động.

F12 để hủy từ sau khi chọn cửa sổ. Khi đang nhập terminal hoặc cắt ảnh, có thể cần Enter hoặc C để thoát hộp đang chờ. Mất focus trong phiên chụp hoặc thử click sẽ hủy. Giữa các phiên cần chuyển focus để cắt ảnh và xác nhận. Kiểm tra foreground và con trỏ ngay trước SendInput vẫn có khoảng trễ nhỏ. F12 không thu hồi được click đã gửi.

Quan sát trực tiếp và đối chiếu before.png với after.png sau khoảng 0,8 giây nếu vẫn giữ focus. Pixel thay đổi có thể do hoạt ảnh. SendInput thành công không chứng minh game đã nhận. Nếu bị chặn, dừng thử.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe smoke.py
```

Unit test dùng ảnh tổng hợp và mô phỏng API gửi input. smoke.py mở cửa sổ mẫu trên desktop, kiểm tra liệt kê cửa sổ, chụp và khớp ảnh thật, không gửi input. Cần desktop tương tác không bị khóa.

probe/win32.py quản lý cửa sổ, focus, F12 và SendInput. probe/capture.py chụp MSS. probe/vision.py kiểm tra ảnh và khớp template. probe/__main__.py điều phối CLI.

## Thử di chuyển trên mặt đất

```powershell
.\.venv\Scripts\python.exe -m probe --ground
```

Chọn cửa sổ theo tiêu đề, chuyển sang game khi được nhắc. Để nhân vật đứng yên và giữ nguyên camera. Kéo khung quanh vùng đất trống có vân đặc trưng, tránh hiệu ứng, NPC và UI. Tâm khung là điểm đến do bạn chọn. Enter rồi chuyển lại game để kiểm tra ảnh mới.

Kiểm tra dấu cộng vàng trong Match. Esc để hủy hoặc Enter để tiếp tục. Chỉ gõ CLICK trong terminal nếu đúng điểm. Alt+Tab về game và không chạm chuột trong khoảng 7 giây. F12 hủy trước khi gửi click. Tool kiểm tra lại ảnh, đặt con trỏ bằng SetCursorPos, kiểm tra thêm một lần rồi gửi một click trái bằng SendInput nếu vẫn đúng tâm. Nếu hủy sau khi đặt chuột, con trỏ có thể ở lại điểm đã chọn.

Quan sát nhân vật và cảnh vật, đối chiếu before.png và after.png. Tool không biết vùng nào đi được và không tự kết luận nhân vật đã di chuyển. Nếu không chắc chắn, thử lại với vùng có nhiều chi tiết tĩnh hơn.

## Đồng bộ công việc giữa hai máy

Khi quay lại máy đã clone, kiểm tra git status trước. Nếu có thay đổi chưa lưu, commit hoặc cất riêng trước khi cập nhật.

```powershell
git status
git pull --ff-only
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-win311.txt
.\.venv\Scripts\python.exe -m unittest -v
```

Sau khi sửa và chạy test, xem kỹ các tệp chuẩn bị đẩy. Nếu Git yêu cầu danh tính, đặt git config user.name và git config user.email trong kho bằng tên và địa chỉ noreply của bạn.

```powershell
git add probe tests README.md requirements.txt constraints-win311.txt smoke.py .gitignore
git diff --cached
git commit -m "Update phase 1 probe and test notes"
git push origin main
```

Nếu hai máy cùng có commit riêng, dừng để đối chiếu lịch sử và hợp nhất trước khi push. Tránh force push. Không commit ảnh game, thông tin đăng nhập hay tệp môi trường cục bộ.
