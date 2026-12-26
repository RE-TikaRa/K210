# Maix-Bit (K210) 备份与工具仓库

## 目录结构
- `firmware_backup/`：第一块板子（COM6）`/flash` 完整备份
  - `boot.py`：竞赛业务代码（二维码 + RGB 色块排序，UART1 9600 波特率，IO8/IO15 PWM 关闭）
  - `main.py`：Sipeed 官方出厂欢迎页
  - `freq.conf`：空文件
- `tools/`：串口调试与图传工具
  - `dump_all.py`：通过 Raw REPL 一键导出板卡 `/flash` 文件
  - `view_cam_fast.py`：1.5 Mbps 高速 JPEG 串口实时图传预览

## 硬件备注
- 主控：Sipeed Maix-Bit V2.0/V2.1 (K210, 16MB Flash, CH552T USB-UART)
- 固件：MaixPy v0.6.2
- 摄像头：OV5642 (0x5642)，兼容 24Pin 0.5mm DVP (OV2640 / OV5640 / OV5642)
- 第二块板子（COM7）：出厂纯净状态（无 `boot.py`），原装摄像头模组损坏，替换好摄像头后主板正常。
