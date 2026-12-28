import sys
from datetime import datetime
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import *

STYLE = """
* { font-family: "Microsoft YaHei UI"; }
QMainWindow { background:#dce9ff; }
QWidget#root { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #a8c9fa,stop:.52 #e9dff2,stop:1 #75a9e9); }
QFrame#sidebar { background:rgba(232,242,255,225); border:1px solid rgba(255,255,255,180); border-radius:20px; }
QLabel#brand { color:#142f61; font-size:22px; font-weight:750; }
QLabel#brandSub { color:#4d6690; font-size:12px; }
QPushButton#nav { text-align:left; color:#19345f; background:transparent; border:0; border-radius:12px; padding:12px 14px; font-size:15px; }
QPushButton#nav:hover { background:rgba(255,255,255,100); }
QPushButton#nav:checked { color:#0875ee; background:rgba(89,158,255,85); font-weight:700; }
QLabel#pageTitle { color:#16315e; font-size:25px; font-weight:700; }
QLabel#heroTime { color:#102e65; font-size:82px; font-weight:650; }
QLabel#heroDate { color:#203f70; font-size:20px; }
QLabel#tagline { color:#24446f; font-size:18px; }
QFrame#glassCard { background:rgba(245,248,255,205); border:1px solid rgba(255,255,255,220); border-radius:20px; }
QLabel#cardTitle { color:#17345f; font-size:17px; font-weight:650; }
QLabel#cardValue { color:#102e65; font-size:34px; font-weight:650; }
QLabel#muted { color:#536b91; font-size:13px; }
QPushButton#primary { background:#0878f9; color:white; border:0; border-radius:12px; padding:11px 18px; font-weight:650; }
QPushButton#primary:hover { background:#0068df; }
QPushButton#soft { background:rgba(255,255,255,170); color:#17345f; border:1px solid rgba(255,255,255,210); border-radius:12px; padding:10px 16px; }
QLineEdit,QSpinBox { background:rgba(255,255,255,210); border:1px solid #b9cbe5; border-radius:9px; padding:9px; color:#17345f; }
"""

def card():
    f=QFrame(); f.setObjectName("glassCard"); return f

class TimeFlow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TimeFlow")
        self.resize(1180,760)
        self.elapsed=0.0; self.sw_running=False
        self.remaining=0; self.cd_running=False; self.cd_total=0
        self.alarms=[]
        self.background_path=""
        self.build_ui()
        self.clock_timer=QTimer(self); self.clock_timer.timeout.connect(self.refresh_clock); self.clock_timer.start(200)
        self.sw_timer=QTimer(self); self.sw_timer.timeout.connect(self.refresh_sw); self.sw_timer.start(50)
        self.cd_timer=QTimer(self); self.cd_timer.timeout.connect(self.refresh_cd); self.cd_timer.start(1000)
        self.refresh_clock()

    def build_ui(self):
        root=QWidget(); root.setObjectName("root")
        layout=QHBoxLayout(root); layout.setContentsMargins(12,12,12,12); layout.setSpacing(14)
        self.sidebar=QFrame(); self.sidebar.setObjectName("sidebar"); self.sidebar.setFixedWidth(225)
        sl=QVBoxLayout(self.sidebar); sl.setContentsMargins(14,22,14,16); sl.setSpacing(6)
        logo=QLabel("◷  TimeFlow"); logo.setObjectName("brand"); sl.addWidget(logo)
        sub=QLabel("让时间更有节奏"); sub.setObjectName("brandSub"); sub.setContentsMargins(42,0,0,12); sl.addWidget(sub)
        sl.addSpacing(18)
        self.nav_buttons=[]
        entries=[("⌂","时钟"),("♧","闹钟"),("⌛","计时器"),("◴","秒表"),("◎","专注模式")]
        for i,(ico,name) in enumerate(entries):
            b=QPushButton(f"{ico}   {name}"); b.setObjectName("nav"); b.setCheckable(True)
            b.clicked.connect(lambda checked=False,n=i:self.go(n)); sl.addWidget(b); self.nav_buttons.append(b)
        line=QFrame(); line.setFrameShape(QFrame.HLine); line.setStyleSheet("color:rgba(50,90,150,45);margin:8px 4px;"); sl.addWidget(line)
        for name,fn in [("▧   背景设置",self.go_settings),("◆   桌面置顶",self.toggle_topmost),("⛶   全屏显示",self.toggle_fullscreen)]:
            b=QPushButton(name); b.setObjectName("nav"); b.clicked.connect(fn); sl.addWidget(b)
        sl.addStretch()
        b=QPushButton("⚙   设置"); b.setObjectName("nav"); b.clicked.connect(self.go_settings); sl.addWidget(b)
        self.stack=QStackedWidget()
        layout.addWidget(self.sidebar); layout.addWidget(self.stack,1)
        self.setCentralWidget(root)
        self.stack.addWidget(self.dashboard_page())
        self.stack.addWidget(self.alarm_page())
        self.stack.addWidget(self.timer_page())
        self.stack.addWidget(self.stopwatch_page())
        self.stack.addWidget(self.focus_page())
        self.stack.addWidget(self.settings_page())
        self.go(0)

    def page_shell(self,title,subtitle=""):
        w=QWidget(); v=QVBoxLayout(w); v.setContentsMargins(28,24,28,24); v.setSpacing(16)
        top=QHBoxLayout(); t=QLabel(title); t.setObjectName("pageTitle"); top.addWidget(t); top.addStretch()
        theme=QLabel("☼  浅色"); theme.setStyleSheet("color:#17345f;background:rgba(255,255,255,130);padding:9px 15px;border-radius:14px;font-weight:600;")
        top.addWidget(theme); v.addLayout(top)
        if subtitle:
            s=QLabel(subtitle); s.setObjectName("muted"); v.addWidget(s)
        return w,v

    def dashboard_page(self):
        w,v=self.page_shell("时钟","")
        v.addStretch(1)
        self.date_label=QLabel(""); self.date_label.setObjectName("heroDate"); self.date_label.setAlignment(Qt.AlignCenter); v.addWidget(self.date_label)
        self.time_label=QLabel("--:--:--"); self.time_label.setObjectName("heroTime"); self.time_label.setAlignment(Qt.AlignCenter); v.addWidget(self.time_label)
        tag=QLabel("──────────    把握现在 · 享受当下    ──────────"); tag.setObjectName("tagline"); tag.setAlignment(Qt.AlignCenter); v.addWidget(tag)
        v.addSpacing(34)
        grid=QGridLayout(); grid.setSpacing(14)
        self.alarm_summary=self.summary_card("♧","闹钟","07:30","每天 · 起床")
        self.timer_summary=self.summary_card("⌛","计时器","25:00","专注工作")
        self.sw_summary=self.summary_card("◴","秒表","00:00.00","准备就绪")
        self.focus_summary=self.summary_card("◎","专注模式","25 分钟","专注 · 高效 · 自律")
        for idx,(c,fn) in enumerate([(self.alarm_summary,lambda:self.go(1)),(self.timer_summary,lambda:self.go(2)),(self.sw_summary,lambda:self.go(3)),(self.focus_summary,lambda:self.go(4))]):
            c.mousePressEvent=lambda event, f=fn:f()
            grid.addWidget(c,idx//2,idx%2)
        v.addLayout(grid); v.addStretch(1)
        return w

    def summary_card(self,icon,title,value,desc):
        c=card(); l=QVBoxLayout(c); l.setContentsMargins(22,18,22,18); l.setSpacing(4)
        head=QHBoxLayout(); a=QLabel(icon+"  "+title); a.setObjectName("cardTitle"); head.addWidget(a); head.addStretch()
        go=QLabel("›"); go.setStyleSheet("font-size:27px;color:#41618f"); head.addWidget(go); l.addLayout(head)
        val=QLabel(value); val.setObjectName("cardValue"); l.addWidget(val)
        d=QLabel(desc); d.setObjectName("muted"); l.addWidget(d)
        return c

    def alarm_page(self):
        w,v=self.page_shell("闹钟","设置提醒时间，别错过重要时刻。")
        c=card(); l=QVBoxLayout(c); l.setContentsMargins(22,22,22,22)
        row=QHBoxLayout(); self.alarm_time=QLineEdit("07:30"); self.alarm_name=QLineEdit("起床")
        add=QPushButton("添加闹钟"); add.setObjectName("primary"); add.clicked.connect(self.add_alarm)
        row.addWidget(self.alarm_time); row.addWidget(self.alarm_name); row.addWidget(add); l.addLayout(row)
        self.alarm_list=QVBoxLayout(); l.addLayout(self.alarm_list); v.addWidget(c); v.addStretch(); return w

    def timer_page(self):
        w,v=self.page_shell("计时器","设置倒计时时长，为当下的任务设定边界。")
        c=card(); l=QVBoxLayout(c); l.setContentsMargins(25,28,25,28); l.setSpacing(18)
        row=QHBoxLayout()
        self.hh=QSpinBox(); self.hh.setRange(0,99); self.hh.setSuffix(" 小时")
        self.mm=QSpinBox(); self.mm.setRange(0,59); self.mm.setValue(25); self.mm.setSuffix(" 分钟")
        self.ss=QSpinBox(); self.ss.setRange(0,59); self.ss.setSuffix(" 秒")
        for q in [self.hh,self.mm,self.ss]:row.addWidget(q)
        l.addLayout(row); self.cd_label=QLabel("00:25:00"); self.cd_label.setObjectName("heroTime"); self.cd_label.setAlignment(Qt.AlignCenter); l.addWidget(self.cd_label)
        self.cd_progress=QProgressBar(); self.cd_progress.setRange(0,100); self.cd_progress.setValue(0); self.cd_progress.setTextVisible(False); l.addWidget(self.cd_progress)
        btns=QHBoxLayout()
        for txt,fn in [("开始",self.start_cd),("暂停",self.pause_cd),("重置",self.reset_cd)]:
            b=QPushButton(txt); b.setObjectName("primary" if txt=="开始" else "soft"); b.clicked.connect(fn); btns.addWidget(b)
        l.addLayout(btns); v.addWidget(c); v.addStretch(); return w

    def stopwatch_page(self):
        w,v=self.page_shell("秒表","精确记录每一段时间。")
        c=card(); l=QVBoxLayout(c); l.setContentsMargins(25,35,25,35)
        self.sw_label=QLabel("00:00:00.00"); self.sw_label.setObjectName("heroTime"); self.sw_label.setAlignment(Qt.AlignCenter); l.addWidget(self.sw_label)
        row=QHBoxLayout()
        for txt,fn in [("开始",self.start_sw),("暂停",self.pause_sw),("重置",self.reset_sw)]:
            b=QPushButton(txt); b.setObjectName("primary" if txt=="开始" else "soft"); b.clicked.connect(fn); row.addWidget(b)
        l.addLayout(row); v.addWidget(c); v.addStretch(); return w

    def focus_page(self):
        w,v=self.page_shell("专注模式","给自己一段不被打扰的时间。")
        c=card(); l=QVBoxLayout(c); l.setContentsMargins(30,40,30,40); l.addStretch()
        title=QLabel("专注当下"); title.setObjectName("pageTitle"); title.setAlignment(Qt.AlignCenter); l.addWidget(title)
        desc=QLabel("建议使用 25 分钟专注 · 5 分钟休息"); desc.setObjectName("muted"); desc.setAlignment(Qt.AlignCenter); l.addWidget(desc)
        b=QPushButton("开始 25 分钟专注"); b.setObjectName("primary"); b.clicked.connect(self.begin_focus); l.addWidget(b,0,Qt.AlignCenter); l.addStretch()
        v.addWidget(c); v.addStretch(); return w

    def settings_page(self):
        w,v=self.page_shell("背景设置","选择一张图片，让 TimeFlow 更符合你的桌面风格。")
        c=card(); l=QVBoxLayout(c); l.setContentsMargins(22,22,22,22)
        row=QHBoxLayout(); self.bg_path=QLineEdit(); self.bg_path.setReadOnly(True); self.bg_path.setPlaceholderText("尚未选择背景图片")
        choose=QPushButton("选择图片"); choose.setObjectName("primary"); choose.clicked.connect(self.choose_bg)
        reset=QPushButton("恢复默认"); reset.setObjectName("soft"); reset.clicked.connect(self.reset_bg)
        row.addWidget(self.bg_path,1); row.addWidget(choose); row.addWidget(reset); l.addLayout(row)
        l.addWidget(QLabel("窗口模式：普通窗口 / 桌面置顶 / 全屏显示",objectName="muted"))
        v.addWidget(c); v.addStretch(); return w

    def go(self,n):
        self.stack.setCurrentIndex(n)
        for i,b in enumerate(self.nav_buttons): b.setChecked(i==n)
    def go_settings(self): self.go(5)
    def refresh_clock(self):
        now=datetime.now()
        if hasattr(self,"time_label"):
            self.time_label.setText(now.strftime("%H:%M:%S"))
            self.date_label.setText(now.strftime("%Y年%m月%d日   %A"))
        for tm,name in self.alarms[:]:
            if now.strftime("%H:%M")==tm:
                QMessageBox.information(self,"闹钟提醒",name+"，时间到了！")
                self.alarms.remove((tm,name)); self.render_alarms()
    def add_alarm(self):
        tm=self.alarm_time.text().strip()
        try: datetime.strptime(tm,"%H:%M")
        except ValueError:
            QMessageBox.warning(self,"时间格式错误","请输入 24 小时制时间，例如 07:30。"); return
        self.alarms.append((tm,self.alarm_name.text().strip() or "闹钟")); self.render_alarms()
    def render_alarms(self):
        while self.alarm_list.count():
            it=self.alarm_list.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        for tm,name in self.alarms:
            lab=QLabel("◷    "+tm+"      "+name); lab.setStyleSheet("padding:12px;background:rgba(255,255,255,130);border-radius:10px;color:#17345f"); self.alarm_list.addWidget(lab)
    def start_cd(self):
        if self.remaining<=0:self.remaining=self.hh.value()*3600+self.mm.value()*60+self.ss.value()
        self.cd_total=max(self.remaining,1); self.cd_running=self.remaining>0; self.show_cd()
    def pause_cd(self): self.cd_running=False
    def reset_cd(self):
        self.cd_running=False; self.remaining=0; self.cd_label.setText(f"{self.hh.value():02d}:{self.mm.value():02d}:{self.ss.value():02d}"); self.cd_progress.setValue(0)
    def refresh_cd(self):
        if self.cd_running:
            self.remaining-=1; self.show_cd()
            if self.remaining<=0:
                self.cd_running=False; QMessageBox.information(self,"计时结束","倒计时已结束！")
    def show_cd(self):
        h,r=divmod(max(0,self.remaining),3600); m,s=divmod(r,60)
        self.cd_label.setText(f"{h:02d}:{m:02d}:{s:02d}")
        self.cd_progress.setValue(int((1-self.remaining/self.cd_total)*100) if self.cd_total else 0)
    def start_sw(self): self.sw_running=True
    def pause_sw(self): self.sw_running=False
    def reset_sw(self): self.sw_running=False; self.elapsed=0; self.sw_label.setText("00:00:00.00")
    def refresh_sw(self):
        if self.sw_running:
            self.elapsed+=.05; h=int(self.elapsed//3600); m=int(self.elapsed%3600//60); s=self.elapsed%60
            self.sw_label.setText(f"{h:02d}:{m:02d}:{s:05.2f}")
    def begin_focus(self):
        self.go(2); self.hh.setValue(0); self.mm.setValue(25); self.ss.setValue(0); self.remaining=0; self.start_cd()
    def toggle_topmost(self):
        self.setWindowFlag(Qt.WindowStaysOnTopHint,not bool(self.windowFlags()&Qt.WindowStaysOnTopHint)); self.show()
    def toggle_fullscreen(self): self.showNormal() if self.isFullScreen() else self.showFullScreen()
    def choose_bg(self):
        p,_=QFileDialog.getOpenFileName(self,"选择背景图片","","图片 (*.png *.jpg *.jpeg *.bmp)")
        if p:
            self.background_path=p; self.bg_path.setText(p)
            self.centralWidget().setStyleSheet(f'QWidget#root{{border-image:url("{p}") 0 0 0 0 stretch stretch;}}')
    def reset_bg(self):
        self.background_path=""; self.bg_path.clear(); self.centralWidget().setStyleSheet("")

if __name__=="__main__":
    app=QApplication(sys.argv); app.setStyle("Fusion"); app.setStyleSheet(STYLE)
    win=TimeFlow(); win.show(); sys.exit(app.exec())
