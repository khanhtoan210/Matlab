% THIẾT LẬP THAM SỐ CƠ BẢN 
% Khoảng cách bộ tương quan (correlator spacing) d = 0.5 chip là tham số chuẩn để tính các chỉ số SQM trong bài báo 
% Trong file cấu hình .txt, cần chỉnh: gpsl1,corrFingers,[-2 -0.5 0 0.5]
d = 0.5; 

% TÍNH TOÁN NHIỄU CHUẨN (BASELINE NOISE)
% Tài liệu định nghĩa sigma_N0 là độ lệch chuẩn của ψ_-2 trong trường hợp sạch (spoof-free). 
% Ở đây ta dùng DS-1 (Dữ liệu động sạch) để làm chuẩn 
load('C:\TEXBAT\results_ds1.mat'); 
ch = 1; % Chọn vệ tinh có công suất cao nhất để phân tích 

% I_noise và Q_noise lấy từ nhánh Noise Finger (thường ở vị trí -2 chip) 
I_N_clean = trackData.channel(ch).I_noise;
Q_N_clean = trackData.channel(ch).Q_noise;
psi_N_clean = hypot(I_N_clean, Q_N_clean);

% sigma_N0: Độ lệch chuẩn nhiễu dùng cho mẫu số công thức 
sigma_N0 = std(psi_N_clean); 

% XỬ LÝ DỮ LIỆU KIỂM THỬ (TEXBAT DS8)
% DS-8 là kịch bản tấn công "Time Push" với carrier phase aligned 
load('C:\TEXBAT\results_ds8.mat');

% Trích xuất các thành phần In-phase (I) và Quadrature (Q) từ bộ tương quan.
% Vị trí file trong code: I_E, Q_E lấy từ dll\codeDiscrim.m; I_P, Q_P từ power\CN0fromSNR.m.
I_E = trackData.channel(ch).I_E; Q_E = trackData.channel(ch).Q_E; % Nhánh Sớm (Early)
I_L = trackData.channel(ch).I_L; Q_L = trackData.channel(ch).Q_L; % Nhánh Muộn (Late)
I_P = trackData.channel(ch).I_P; Q_P = trackData.channel(ch).Q_P; % Nhánh Chính (Prompt)

% Tính biên độ (Magnitude) của các nhánh tương quan (psi) [1].
psi_E = hypot(I_E, Q_E); % Tương ứng ký hiệu \psi_{-d} trong bài báo
psi_L = hypot(I_L, Q_L); % Tương ứng ký hiệu \psi_{+d} trong bài báo
psi_P = hypot(I_P, Q_P) + eps; % Tương ứng ký hiệu \psi_{P}

% TRIỂN KHAI CÁC CÔNG THỨC SQM 
% 1. Symmetric Differences (m_sd) - Đo sự lệch đối xứng giữa hai nhánh Sớm và Muộn so với mức nhiễu.
% Chỉ số này sẽ vọt cao khi spoofer chiếm quyền điều khiển
m_sd = abs(psi_E - psi_L) / sigma_N0;

% 2. Manfredini Metric (m_fred) - So sánh sự lệch Early-Late với biên độ Prompt.
% Cực kỳ nhạy với các biến dạng nhỏ lúc spoofer mới bắt đầu "kéo" đỉnh
m_fred = abs(psi_E - psi_L) / psi_P;

% LÀM MỊN VÀ XỬ LÝ SỐ LIỆU 
% Bài báo trích xuất đặc trưng bằng cách lấy trung bình trong cửa sổ 20ms
% Ở đây dùng movmean để giảm nhiễu trắng trên đồ thị.
window = 50; 
m_sd_smooth = movmean(m_sd, window);
m_fred_smooth = movmean(m_fred, window);

% Bỏ qua 250 mẫu đầu (5 giây) để tránh hiện tượng quá độ khi bộ thu mới khóa vệ tinh 
valid_idx = 250:length(m_sd_smooth);
m_sd_plot = m_sd_smooth(valid_idx);
m_fred_plot = m_fred_smooth(valid_idx);

% THIẾT LẬP NGƯỠNG PHÁT HIỆN (THRESHOLD) 
% Ngưỡng được tính dựa trên xác suất báo động giả (FPR) mong muốn (thường 1% hoặc 5%) 
% Ở đây ta tính ngưỡng dựa trên 500 mẫu đầu của file ds8 (giả định chưa bị tấn công).
T_sd = mean(m_sd_plot(1:500)) + 3*std(m_sd_plot(1:500));
T_fred = mean(m_fred_plot(1:500)) + 3*std(m_fred_plot(1:500));

% HIỂN THỊ KẾT QUẢ
figure;
subplot(2,1,1); plot(m_sd_plot); hold on; yline(T_sd, 'r--');
title('Chỉ số Symmetric Differences (m_{sd})');
subplot(2,1,2); plot(m_fred_plot); hold on; yline(T_fred, 'r--');
title('Chỉ số Manfredini Metric (m_{fred})');