import sys, time, json, os, calendar
from datetime import datetime, timedelta
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QTime
from PySide6.QtGui import QFont, QAction
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame, QGridLayout, QLineEdit, QSpinBox,
    QCheckBox, QListWidget, QListWidgetItem, QMessageBox, QComboBox, QCalendarWidget,
    QProgressBar, QInputDialog, QButtonGroup)

APP_DIR = Path.home() / ".timeflow"
APP_DIR.mkdir(exist_ok=True)
SETTINGS = APP_DIR / "settings.json"

DARK = """
QWidget { background:#17191f; color:#f4f5f7; font-family:'Segoe UI'; font-size:14px; }
QFrame#sidebar { background:#20232b; border:0; }
QLabel#brand { font-size:22px; font-weight:700; color:#f7f8fb; padding:12px 8px; }
QLabel#muted { color:#9da5b4; }
QPushButton { background:#292e39; border:1px solid #363d4a; border-radius:10px; padding:10px 16px; }
QPushButton:hover { background:#353d4b; border-color:#6c8fd6; }
QPushButton:pressed { background:#4569a8; }
QPushButton:checked { background:#304b78; border:1px solid #6e9eea; color:white; }
QPushButton:disabled { color:#727987; background:#242832; }
QLineEdit,QSpinBox,QComboBox { background:#242832; border:1px solid #414958; border-radius:9px; padding:9px; }
QLineEdit:focus,QSpinBox:focus,QComboBox:focus { border:2px solid #79a7f2; }
QListWidget { background:#222630; border:1px solid #343b48; border-radius:12px; padding:6px; }
QListWidget::item { padding:10px; border-radius:8px; }
QListWidget::item:selected { background:#304b78; }
QCalendarWidget QWidget { background:#242832; }
QProgressBar { border:0; background:#303642; border-radius:6px; height:10px; text-align:center; }
QProgressBar::chunk { background:#7da8f5; border-radius:6px; }
"""
LIGHT = """
QWidget { background:#f5f6f8; color:#20242b; font-family:'Segoe UI'; font-size:14px; }
QFrame#sidebar { background:#ffffff; border:0; }
QLabel#brand { font-size:22px; font-weight:700; color:#1d2634; padding:12px 8px; }
QLabel#muted { color:#697586; }
QPushButton { background:#ffffff; border:1px solid #dce1e8; border-radius:10px; padding:10px 16px; }
QPushButton:hover { background:#edf3fc; border-color:#8aace5; }
QPushButton:pressed { background:#dce9fc; }
QPushButton:checked { background:#e3edff; border:1px solid #7ca5e8; color:#1e4c91; }
QPushButton:disabled { color:#a1a8b2; background:#f0f1f3; }
QLineEdit,QSpinBox,QComboBox { background:#ffffff; border:1px solid #d5dbe4; border-radius:9px; padding:9px; }
QLineEdit:focus,QSpinBox:focus,QComboBox:focus { border:2px solid #5d8edc; }
QListWidget { background:#ffffff; border:1px solid #dce1e8; border-radius:12px; padding:6px; }
QListWidget::item { padding:10px; border-radius:8px; }
QListWidget::item:selected { background:#e3edff; color:#1e4c91; }
QCalendarWidget QWidget { background:#ffffff; }
QProgressBar { border:0; background:#dfe4eb; border-radius:6px; height:10px; text-align:center; }
QProgressBar::chunk { background:#5c8fe0; border-radius:6px; }
"""

def heading(title, subtitle=""):
    box=QVBoxLayout()
    h=QLabel(title); h.setStyleSheet("font-size:26px;font-weight:700;")
    box.addWidget(h)
    if subtitle:
        s=QLabel(subtitle); s.setObjectName("muted"); box.addWidget(s)
    return box

def button(text, callback, checkable=False):
    b=QPushButton(text); b.setCursor(Qt.PointingHandCursor); b.setCheckable(checkable)
    if callback: b.clicked.connect(callback)
    return b

class Page(QWidget):
    def __init__(self):
        super().__init__()
        self.layout=QVBoxLayout(self); self.layout.setContentsMargins(30,26,30,28); self.layout.setSpacing(18)

class ClockPage(Page):
    def __init__(self):
        super().__init__()
        self.layout.addLayout(heading("时钟","让时间清晰、安静地呈现在眼前"))
        self.time=QLabel(); self.time.setAlignment(Qt.AlignCenter)
        self.time.setStyleSheet("font-size:76px;font-weight:300;letter-spacing:2px;")
        self.date=QLabel(); self.date.setObjectName("muted"); self.date.setAlignment(Qt.AlignCenter)
        self.date.setStyleSheet("font-size:18px;")
        self.layout.addStretch(); self.layout.addWidget(self.time); self.layout.addWidget(self.date); self.layout.addStretch()
        self.refresh()
    def refresh(self):
        now=datetime.now()
        self.time.setText(now.strftime("%H:%M:%S"))
        self.date.setText(now.strftime("%Y年%m月%d日  %A"))

class StopwatchPage(Page):
    def __init__(self):
        super().__init__(); self.elapsed=0; self.running=False; self.last=0
        self.layout.addLayout(heading("秒表","精确记录经过的时间，并保存分段成绩"))
        self.display=QLabel("00:00.00"); self.display.setAlignment(Qt.AlignCenter); self.display.setStyleSheet("font-size:62px;font-weight:300;")
        self.layout.addWidget(self.display)
        row=QHBoxLayout()
        self.start=button("开始",self.toggle); self.lap=button("记录分段",self.add_lap); self.reset=button("重置",self.reset_all)
        row.addStretch(); row.addWidget(self.start); row.addWidget(self.lap); row.addWidget(self.reset); row.addStretch()
        self.layout.addLayout(row); self.list=QListWidget(); self.layout.addWidget(self.list)
        self.tick=QTimer(self); self.tick.timeout.connect(self.update_time); self.tick.start(30)
    def update_time(self):
        v=self.elapsed+(time.monotonic()-self.last if self.running else 0)
        m=int(v//60); s=v%60
        self.display.setText(f"{m:02d}:{s:05.2f}")
    def toggle(self):
        if self.running: self.elapsed+=time.monotonic()-self.last; self.running=False; self.start.setText("继续")
        else: self.last=time.monotonic(); self.running=True; self.start.setText("暂停")
    def add_lap(self):
        if not self.running and self.elapsed==0: self.notice("请先开始秒表"); return
        v=self.elapsed+(time.monotonic()-self.last if self.running else 0)
        self.list.insertItem(0,f"分段 {self.list.count()+1:02d}     {int(v//60):02d}:{v%60:05.2f}")
    def reset_all(self):
        self.running=False; self.elapsed=0; self.start.setText("开始"); self.list.clear(); self.update_time()
    def notice(self,msg): QMessageBox.information(self,"TimeFlow",msg)

class CountdownPage(Page):
    def __init__(self):
        super().__init__(); self.total=300; self.left=300; self.running=False; self.last=0
        self.layout.addLayout(heading("倒计时","设定时长，专注当下"))
        row=QHBoxLayout(); self.hh=QSpinBox(); self.hh.setRange(0,99); self.hh.setSuffix(" 小时")
        self.mm=QSpinBox(); self.mm.setRange(0,59); self.mm.setValue(5); self.mm.setSuffix(" 分钟")
        self.ss=QSpinBox(); self.ss.setRange(0,59); self.ss.setSuffix(" 秒")
        for w in (self.hh,self.mm,self.ss): row.addWidget(w)
        self.layout.addLayout(row)
        self.display=QLabel("05:00"); self.display.setAlignment(Qt.AlignCenter); self.display.setStyleSheet("font-size:64px;font-weight:300;")
        self.layout.addWidget(self.display)
        self.progress=QProgressBar(); self.progress.setRange(0,1000); self.layout.addWidget(self.progress)
        actions=QHBoxLayout(); self.go=button("开始",self.toggle); actions.addStretch(); actions.addWidget(self.go); actions.addWidget(button("重置",self.reset)); actions.addStretch(); self.layout.addLayout(actions); self.layout.addStretch()
        self.tick=QTimer(self); self.tick.timeout.connect(self.step); self.tick.start(100)
    def toggle(self):
        if self.running:
            self.left=max(0,self.left-(time.monotonic()-self.last)); self.running=False; self.go.setText("继续")
        else:
            if self.left<=0: self.total=self.hh.value()*3600+self.mm.value()*60+self.ss.value(); self.left=self.total
            if self.left<=0: QMessageBox.information(self,"倒计时","请先设置一个大于零的时长。"); return
            self.last=time.monotonic(); self.running=True; self.go.setText("暂停")
    def step(self):
        if self.running:
            self.left=max(0,self.left-(time.monotonic()-self.last)); self.last=time.monotonic()
            if self.left<=0:
                self.running=False; self.go.setText("开始"); QApplication.beep(); QMessageBox.information(self,"倒计时结束","时间到啦！")
        n=int(self.left); self.display.setText(f"{n//3600:02d}:{(n%3600)//60:02d}:{n%60:02d}" if n>=3600 else f"{n//60:02d}:{n%60:02d}")
        self.progress.setValue(int(1000*(1-self.left/self.total)) if self.total else 0)
    def reset(self):
        self.running=False; self.total=self.hh.value()*3600+self.mm.value()*60+self.ss.value(); self.left=self.total; self.go.setText("开始"); self.step()

class AlarmPage(Page):
    def __init__(self):
        super().__init__(); self.alarms=[]
        self.layout.addLayout(heading("闹钟","添加提醒；应用运行期间会准时提示"))
        row=QHBoxLayout(); self.time=QLineEdit("07:30"); self.time.setPlaceholderText("HH:MM")
        self.label=QLineEdit(); self.label.setPlaceholderText("提醒名称（例如：起床）")
        row.addWidget(self.time); row.addWidget(self.label); row.addWidget(button("添加闹钟",self.add)); self.layout.addLayout(row)
        self.list=QListWidget(); self.layout.addWidget(self.list); self.layout.addStretch()
        self.tick=QTimer(self); self.tick.timeout.connect(self.check); self.tick.start(10000)
    def add(self):
        t=self.time.text().strip()
        try: datetime.strptime(t,"%H:%M")
        except ValueError: QMessageBox.warning(self,"时间格式","请输入有效时间，例如 07:30。"); return
        name=self.label.text().strip() or "闹钟"
        self.alarms.append({"time":t,"name":name,"enabled":True,"last":""}); self.render(); self.label.clear()
    def render(self):
        self.list.clear()
        for i,a in enumerate(self.alarms):
            item=QListWidgetItem(f"{a['time']}    {a['name']}    {'已开启' if a['enabled'] else '已关闭'}")
            self.list.addItem(item)
            # action controls are supplied below through item context menu
        self.list.setContextMenuPolicy(Qt.CustomContextMenu); self.list.customContextMenuRequested.connect(self.menu)
    def menu(self,pos):
        item=self.list.itemAt(pos)
        if not item:return
        i=self.list.row(item); a=self.alarms[i]
        from PySide6.QtWidgets import QMenu
        m=QMenu(self); act=m.addAction("停用" if a["enabled"] else "启用"); delete=m.addAction("删除")
        chosen=m.exec(self.list.mapToGlobal(pos))
        if chosen==act: a["enabled"]=not a["enabled"]; self.render()
        elif chosen==delete: self.alarms.pop(i); self.render()
    def check(self):
        now=datetime.now(); stamp=now.strftime("%Y-%m-%d %H:%M")
        for a in self.alarms:
            if a["enabled"] and a["time"]==now.strftime("%H:%M") and a["last"]!=stamp:
                a["last"]=stamp; QApplication.beep(); QMessageBox.information(self,a["name"],f"闹钟提醒：{a['name']}")

class FocusPage(Page):
    def __init__(self):
        super().__init__(); self.remaining=25*60; self.running=False; self.last=0
        self.layout.addLayout(heading("专注模式","给重要的事情留出一段不被打扰的时间"))
        self.display=QLabel("25:00"); self.display.setAlignment(Qt.AlignCenter); self.display.setStyleSheet("font-size:68px;font-weight:300;")
        self.layout.addStretch(); self.layout.addWidget(self.display)
        self.status=QLabel("准备开始 · 25 分钟"); self.status.setAlignment(Qt.AlignCenter); self.status.setObjectName("muted"); self.layout.addWidget(self.status)
        row=QHBoxLayout(); row.addStretch(); self.go=button("开始专注",self.toggle); row.addWidget(self.go); row.addWidget(button("结束",self.stop)); row.addStretch(); self.layout.addLayout(row); self.layout.addStretch()
        self.tick=QTimer(self); self.tick.timeout.connect(self.step); self.tick.start(250)
    def toggle(self):
        if self.running: self.remaining=max(0,self.remaining-(time.monotonic()-self.last)); self.running=False; self.go.setText("继续专注"); self.status.setText("已暂停")
        else: self.last=time.monotonic(); self.running=True; self.go.setText("暂停"); self.status.setText("专注进行中")
    def step(self):
        if self.running:
            self.remaining=max(0,self.remaining-(time.monotonic()-self.last)); self.last=time.monotonic()
            if self.remaining<=0:
                self.running=False; self.go.setText("开始专注"); self.status.setText("本轮专注完成"); QApplication.beep(); QMessageBox.information(self,"专注完成","做得不错，休息一下吧。")
        self.display.setText(f"{int(self.remaining)//60:02d}:{int(self.remaining)%60:02d}")
    def stop(self):
        self.running=False; self.remaining=25*60; self.go.setText("开始专注"); self.status.setText("准备开始 · 25 分钟"); self.step()

class CalendarPage(Page):
    def __init__(self):
        super().__init__(); self.layout.addLayout(heading("日历","查看日期，安排你的时间"))
        self.cal=QCalendarWidget(); self.cal.setGridVisible(True); self.cal.setMinimumHeight(400); self.layout.addWidget(self.cal)
        self.info=QLabel(); self.info.setObjectName("muted"); self.layout.addWidget(self.info)
        self.cal.selectionChanged.connect(self.update); self.update()
    def update(self):
        d=self.cal.selectedDate(); self.info.setText(d.toString("yyyy年M月d日  dddd"))

class SettingsPage(Page):
    def __init__(self, app):
        super().__init__(); self.app=app; self.layout.addLayout(heading("设置","调整 TimeFlow 的显示偏好"))
        self.layout.addWidget(QLabel("外观主题"))
        self.theme=QComboBox(); self.theme.addItems(["深色","浅色"]); self.theme.setCurrentText("深色" if app.dark else "浅色")
        self.theme.currentTextChanged.connect(lambda x: app.set_theme(x=="深色")); self.layout.addWidget(self.theme)
        self.layout.addWidget(QLabel("时间格式"))
        self.format=QComboBox(); self.format.addItems(["24 小时制","12 小时制"]); self.layout.addWidget(self.format)
        self.layout.addWidget(QLabel("提示：闹钟目前在应用运行期间生效。")); self.layout.addStretch()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("TimeFlow"); self.resize(1080,720); self.setMinimumSize(800,560)
        self.dark=True
        central=QWidget(); self.setCentralWidget(central); outer=QHBoxLayout(central); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        side=QFrame(); side.setObjectName("sidebar"); side.setFixedWidth(220); sl=QVBoxLayout(side); sl.setContentsMargins(16,22,16,18); sl.setSpacing(8)
        brand=QLabel("◷  TimeFlow"); brand.setObjectName("brand"); sl.addWidget(brand)
        desc=QLabel("时间管理"); desc.setObjectName("muted"); sl.addWidget(desc)
        self.stack=QStackedWidget(); self.pages=[ClockPage(),AlarmPage(),StopwatchPage(),CountdownPage(),FocusPage(),CalendarPage()]
        names=["时钟","闹钟","秒表","倒计时","专注模式","日历"]
        icons=["◷","◉","◴","◷","◎","▦"]
        self.nav=QButtonGroup(self); self.nav.setExclusive(True)
        for i,(name,icon) in enumerate(zip(names,icons)):
            b=QPushButton(f"{icon}   {name}"); b.setCheckable(True); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda checked,idx=i:self.switch(idx)); self.nav.addButton(b,i); sl.addWidget(b)
        sl.addStretch()
        self.settings=button("⚙   设置",lambda:self.switch(6)); sl.addWidget(self.settings)
        self.settings_page=SettingsPage(self)
        for p in self.pages+[self.settings_page]: self.stack.addWidget(p)
        outer.addWidget(side); outer.addWidget(self.stack,1)
        self.nav.button(0).setChecked(True)
        self.clocktick=QTimer(self); self.clocktick.timeout.connect(self.pages[0].refresh); self.clocktick.start(250)
        self.set_theme(True)
    def switch(self,i):
        self.stack.setCurrentIndex(i)
        for idx in range(6): self.nav.button(idx).setChecked(idx==i)
        self.statusBar().showMessage(f"已打开：{['时钟','闹钟','秒表','倒计时','专注模式','日历','设置'][i]}",1800)
    def set_theme(self,dark):
        self.dark=dark; self.setStyleSheet(DARK if dark else LIGHT)
        self.statusBar().showMessage("外观已切换并即时生效",1800)

def main():
    app=QApplication(sys.argv); app.setApplicationName("TimeFlow"); app.setFont(QFont("Segoe UI",10))
    w=MainWindow(); w.show(); sys.exit(app.exec())
