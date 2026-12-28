# TimeFlow — Fluent Windows Clock

中文 Windows 桌面时钟应用，基于 PySide6。

## 功能
- 时钟：实时显示时间和日期
- 秒表：开始、暂停、继续、重置、分段记录
- 倒计时：自定义时长、开始/暂停/继续/重置、结束提示
- 闹钟：添加、启用/停用、删除（应用运行期间提醒）
- 专注：25 分钟专注计时，可暂停/结束
- 日历：月视图与日期选择
- 设置：浅色/深色主题、12/24 小时制

## 本机运行
```bash
python -m pip install -r requirements.txt
python main.py
```

## GitHub Actions 云端构建
将项目文件上传到仓库根目录，在 Actions 中运行 `Build Windows EXE`，完成后下载 `TimeFlow-Windows-EXE` artifact。

> 说明：这是可运行的首版工程。闹钟提醒依赖应用运行；系统级后台通知、桌面悬浮窗、世界时钟和真实翻页动画可在后续版本继续完善。
