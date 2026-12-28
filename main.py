import sys
from datetime import datetime
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import *

STYLE = """
QWidget {font-family:'Microsoft YaHei UI'; background:#f5f6f8; color:#20242a;}
QFrame#side,QFrame#card {background:white;border:1px solid #e6e9ef;border-radius:16px;}
QLabel#brand {font-size:22px;font-weight:700;color:#1769d2;padding:12px;}
QLabel#title {font-size:26px;font-weight:650;}
QLabel#clock {font-size:68px;font-weight:300;}
QLabel#muted {color:#747b87;}
QPushButton {background:#1769d2;color:white;border:0;border-radius:9px;padding:10px 18px;}
QPushButton:hover {background:#0e5dbf;}
QPushButton#nav {text-align:left;background:transparent;color:#303640;padding:13px;}
QPushButton#nav:checked {background:#e8f1fd;color:#1769d2;font-weight:600;}
QLineEdit,QSpinBox {background:white;border:1px solid #d8dde6;border-radius:8px;padding:8px;}
"""

class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TimeFlow"); self.resize(1080,720)
        self.sw=0.0; self.sw_on=False; self.left=0; self.cd_on=False
        base=QWidget(); layout=QHBoxLayout(base); layout.setContentsMargins(18,18,18,18); layout.setSpacing(18)
        side=QFrame(); side.setObjectName("side"); side.setFixedWidth(215)
        sv=QVBoxLayout(side); sv.addWidget(QLabel("◷  TimeFlow",objectName="brand"))
        self.stack=QStackedWidget(); self.nav=[]
        for i,name in enumerate(["时钟","闹钟","计时器","秒表","专注","设置"]):
            b=QPushButton("   "+name); b.setObjectName("nav"); b.setCheckable(True)
            b.clicked.connect(lambda _,n=i:self.go(n)); sv.addWidget(b); self.nav.append(b)
        sv.addStretch(); sv.addWidget(QLabel("简洁 · 专注 · 高效",objectName="muted"))
        layout.addWidget(side); layout.addWidget(self.stack,1); self.setCentralWidget(base)
        self.stack.addWidget(self.clock_page()); self.stack.addWidget(self.alarm_page())
        self.stack.addWidget(self.timer_page()); self.stack.addWidget(self.stopwatch_page())
        self.stack.addWidget(self.focus_page()); self.stack.addWidget(self.settings_page()); self.go(0)
        self.t=QTimer(self); self.t.timeout.connect(self.tick); self.t.start(100)
        self.cdt=QTimer(self); self.cdt.timeout.connect(self.count_tick); self.cdt.start(1000)
        self.swt=QTimer(self); self.swt.timeout.connect(self.sw_tick); self.swt.start(50)

    def page(self,title,sub=""):
        w=QWidget(); v=QVBoxLayout(w); v.setContentsMargins(28,24,28,24); v.addWidget(QLabel(title,objectName="title"))
        if sub:v.addWidget(QLabel(sub,objectName="muted"))
        v.addStretch(); return w,v
    def card(self):
        c=QFrame(); c.setObjectName("card"); return c
    def clock_page(self):
        w,v=self.page("时钟","当前本地时间")
        c=self.card(); x=QVBoxLayout(c); x.addStretch()
        self.clock=QLabel("--:--:--",objectName="clock"); self.clock.setAlignment(Qt.AlignCenter)
        self.date=QLabel("",objectName="muted"); self.date.setAlignment(Qt.AlignCenter)
        x.addWidget(self.clock); x.addWidget(self.date); x.addStretch(); v.insertWidget(2,c,1)
        row=QHBoxLayout()
        for txt,fn in [("桌面置顶",self.float_mode),("全屏显示",self.full_mode)]:
            b=QPushButton(txt); b.clicked.connect(fn); row.addWidget(b)
        row.addStretch(); v.addLayout(row); return w
    def alarm_page(self):
        w,v=self.page("闹钟","添加时间提醒（应用运行时生效）")
        c=self.card(); x=QVBoxLayout(c); row=QHBoxLayout()
        self.at=QLineEdit("07:00"); self.an=QLineEdit("起床"); b=QPushButton("添加闹钟"); b.clicked.connect(self.add_alarm)
        row.addWidget(self.at); row.addWidget(self.an); row.addWidget(b); x.addLayout(row)
        self.alarms=QVBoxLayout(); x.addLayout(self.alarms); v.insertWidget(2,c,1); self.alarm_data=[]; return w
    def timer_page(self):
        w,v=self.page("计时器","设置时长并开始倒计时")
        c=self.card(); x=QVBoxLayout(c); row=QHBoxLayout()
        self.hh=QSpinBox(); self.hh.setRange(0,99); self.hh.setSuffix(" 小时")
        self.mm=QSpinBox(); self.mm.setRange(0,59); self.mm.setValue(5); self.mm.setSuffix(" 分钟")
        self.ss=QSpinBox(); self.ss.setRange(0,59); self.ss.setSuffix(" 秒")
        for q in [self.hh,self.mm,self.ss]:row.addWidget(q)
        x.addLayout(row); self.count=QLabel("00:05:00",objectName="clock"); self.count.setAlignment(Qt.AlignCenter); x.addWidget(self.count)
        r=QHBoxLayout()
        for txt,fn in [("开始",self.start_cd),("暂停",self.pause_cd),("重置",self.reset_cd)]:
            b=QPushButton(txt); b.clicked.connect(fn); r.addWidget(b)
        x.addLayout(r); v.insertWidget(2,c,1); return w
    def stopwatch_page(self):
        w,v=self.page("秒表","记录经过的时间")
        c=self.card(); x=QVBoxLayout(c); self.swlabel=QLabel("00:00:00.00",objectName="clock"); self.swlabel.setAlignment(Qt.AlignCenter); x.addWidget(self.swlabel)
        r=QHBoxLayout()
        for txt,fn in [("开始",lambda:setattr(self,"sw_on",True)),("暂停",lambda:setattr(self,"sw_on",False)),("重置",self.reset_sw)]:
            b=QPushButton(txt); b.clicked.connect(fn); r.addWidget(b)
        x.addLayout(r); v.insertWidget(2,c,1); return w
    def focus_page(self):
        w,v=self.page("专注","用一段安静时间完成重要任务")
        c=self.card(); x=QVBoxLayout(c); x.addStretch()
        x.addWidget(QLabel("专注模式",objectName="title"),0,Qt.AlignCenter)
        x.addWidget(QLabel("25 分钟专注计时",objectName="muted"),0,Qt.AlignCenter)
        b=QPushButton("开始专注"); b.clicked.connect(lambda:(self.go(2),self.hh.setValue(0),self.mm.setValue(25),self.ss.setValue(0),self.start_cd()))
        x.addWidget(b,0,Qt.AlignCenter); x.addStretch(); v.insertWidget(2,c,1); return w
    def settings_page(self):
        w,v=self.page("设置","自定义外观与窗口行为")
        c=self.card(); x=QVBoxLayout(c); row=QHBoxLayout()
        self.path=QLineEdit(); self.path.setReadOnly(True); self.path.setPlaceholderText("尚未选择背景图片")
        b=QPushButton("选择背景图片"); b.clicked.connect(self.pick_bg)
        clear=QPushButton("清除背景"); clear.clicked.connect(lambda:(self.setStyleSheet(STYLE),self.path.clear()))
        row.addWidget(self.path); row.addWidget(b); row.addWidget(clear); x.addLayout(row)
        x.addWidget(QLabel("TimeFlow 中文版 · Windows 11 风格界面",objectName="muted"))
        v.insertWidget(2,c,1); return w
    def go(self,n):
        self.stack.setCurrentIndex(n)
        for i,b in enumerate(self.nav):b.setChecked(i==n)
    def tick(self):
        now=datetime.now(); self.clock.setText(now.strftime("%H:%M:%S")); self.date.setText(now.strftime("%Y年%m月%d日  %A"))
        for tm,name in self.alarm_data[:]:
            if now.strftime("%H:%M")==tm:
                QMessageBox.information(self,"闹钟提醒",name+"，时间到了！"); self.alarm_data.remove((tm,name))
    def add_alarm(self):
        tm=self.at.text().strip()
        try:datetime.strptime(tm,"%H:%M")
        except ValueError:QMessageBox.warning(self,"格式错误","请输入例如 07:30 的时间");return
        name=self.an.text().strip() or "闹钟"; self.alarm_data.append((tm,name)); QLabel # no-op
        lab=QLabel("◷   "+tm+"     "+name); lab.setStyleSheet("padding:10px;background:#f4f6f9;border-radius:8px"); self.alarms.addWidget(lab)
    def start_cd(self):
        if self.left<=0:self.left=self.hh.value()*3600+self.mm.value()*60+self.ss.value()
        self.cd_on=self.left>0; self.show_count()
    def pause_cd(self):self.cd_on=False
    def reset_cd(self):
        self.cd_on=False; self.left=0; self.count.setText(f"{self.hh.value():02d}:{self.mm.value():02d}:{self.ss.value():02d}")
    def count_tick(self):
        if self.cd_on:
            self.left-=1; self.show_count()
            if self.left<=0:self.cd_on=False; QMessageBox.information(self,"计时结束","倒计时已结束！")
    def show_count(self):
        h,r=divmod(max(0,self.left),3600); m,s=divmod(r,60); self.count.setText(f"{h:02d}:{m:02d}:{s:02d}")
    def sw_tick(self):
        if self.sw_on:
            self.sw+=.05; h=int(self.sw//3600); m=int(self.sw%3600//60); s=self.sw%60
            self.swlabel.setText(f"{h:02d}:{m:02d}:{s:05.2f}")
    def reset_sw(self):self.sw_on=False;self.sw=0;self.swlabel.setText("00:00:00.00")
    def float_mode(self):
        self.setWindowFlag(Qt.WindowStaysOnTopHint,not bool(self.windowFlags()&Qt.WindowStaysOnTopHint));self.show()
    def full_mode(self):self.showNormal() if self.isFullScreen() else self.showFullScreen()
    def pick_bg(self):
        p,_=QFileDialog.getOpenFileName(self,"选择背景图片","","图片 (*.png *.jpg *.jpeg *.bmp)")
        if p:self.path.setText(p);self.setStyleSheet(STYLE+f' QMainWindow{{border-image:url("{p}") 0 0 0 0 stretch stretch;}}')

if __name__=="__main__":
    app=QApplication(sys.argv);app.setStyle("Fusion");app.setStyleSheet(STYLE);win=App();win.show();sys.exit(app.exec())
