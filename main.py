# === Import library Kivy untuk membangun UI aplikasi ===
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.uix.scrollview import ScrollView

# Import teks instruksi dan modul logika tes Ruffier
from instructions import txt_instruction, txt_test1, txt_test2, txt_test3, txt_sits
from ruffier import test

# Import widget kustom: timer, animasi sit-up, animasi pelari
from seconds import Seconds
from sits import Sits
from runner import Runner

# Pengaturan warna latar belakang window dan warna tombol
Window.clearcolor = (.1, 0.59, 0.47, 0)
btn_color = (0.98, 0.31, 0.8, 1)

# Variabel global untuk menyimpan data pengguna dan hasil pengukuran denyut nadi
age = 7
name = ""
p1, p2, p3 = 0, 0, 0  # p1=denyut awal, p2=denyut setelah aktivitas, p3=denyut setelah istirahat

# Fungsi pembantu: mengonversi string ke integer, return False jika gagal
def check_int(str_num):
    try:
        return int(str_num)
    except:
        return False

# =============================================
# Screen 1: Halaman instruksi dan input data diri
# =============================================
class InstrScr(Screen):
   def __init__(self, **kwargs):
       super().__init__(**kwargs)

       # Label instruksi tes Ruffier
       instr = Label(text=txt_instruction)

       # Input nama dan umur pengguna
       lbl1 = Label(text='Enter your name:', halign='right')
       self.in_name = TextInput(multiline=False)
       lbl2 = Label(text='Enter your age:', halign='right')

       self.in_age = TextInput(text='7', multiline=False)
       self.btn = Button(text='Start', size_hint=(0.3, 0.2), pos_hint={'center_x': 0.5})
       self.btn.background_color = btn_color
       self.btn.on_press = self.next

       # Menyusun layout baris input
       line1 = BoxLayout(size_hint=(0.8, None), height='30sp')
       line2 = BoxLayout(size_hint=(0.8, None), height='30sp')
       line1.add_widget(lbl1)
       line1.add_widget(self.in_name)
       line2.add_widget(lbl2)
       line2.add_widget(self.in_age)

       # Menyusun layout utama secara vertikal
       outer = BoxLayout(orientation='vertical', padding=8, spacing=8)
       outer.add_widget(instr)
       outer.add_widget(line1)
       outer.add_widget(line2)
       outer.add_widget(self.btn)

       self.add_widget(outer)

   def next(self):
    """Validasi input dan pindah ke screen pengukuran denyut nadi pertama"""
    name = self.in_name.text
    age = check_int(self.in_age.text)
    if age == False or age < 7:
      age = 7
      self.in_age.text = str(age)
    else:
      self.manager.current = 'pulse1'

# =============================================
# Screen 2: Pengukuran denyut nadi pertama (P1) - sebelum aktivitas
# =============================================
class PulseScr(Screen):
   def __init__(self, **kwargs):
       super().__init__(**kwargs)
       self.next_screen = False

       instr = Label(text=txt_test1)
       self.lbl_sec = Seconds(15)  # Timer countdown 15 detik
       self.lbl_sec.bind(done=self.sec_finished)

       # Input hasil hitungan denyut nadi
       line = BoxLayout(size_hint=(0.8, None), height='30sp')
       lbl_result = Label(text='Enter the result:', halign='right')
       self.in_result = TextInput(text='0', multiline=False)
       self.in_result.set_disabled(True)  # Disabled sampai timer selesai

       line.add_widget(lbl_result)
       line.add_widget(self.in_result)

       self.btn = Button(text='Start', size_hint=(0.3, 0.4), pos_hint={'center_x': 0.5})
       self.btn.background_color = btn_color
       self.btn.on_press = self.next

       outer = BoxLayout(orientation='vertical', padding=8, spacing=8)
       outer.add_widget(instr)
       outer.add_widget(self.lbl_sec)
       outer.add_widget(line)
       outer.add_widget(self.btn)

       self.add_widget(outer)

   def sec_finished(self, *args):
       """Dipanggil saat timer selesai — aktifkan input dan tombol lanjut"""
       self.next_screen = True
       self.in_result.set_disabled(False)
       self.btn.set_disabled(False)
       self.btn.text = 'Continue'

   def next(self):
       """Mulai timer atau simpan hasil P1 dan pindah ke screen sit-up"""
       if not self.next_screen:
           self.btn.set_disabled(True)
           self.lbl_sec.start()
       else:
           global p1
           p1 = check_int(self.in_result.text)
           if p1 == False or p1 <= 0:
               p1 = 0
               self.in_result.text = str(p1)
           else:
               self.manager.current = 'sits'

# =============================================
# Screen 3: Aktivitas squats (30 kali) dengan animasi
# =============================================
class CheckSits(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.next_screen = False

        instr = Label(text=txt_sits, size_hint=(0.5, 1))
        self.lbl_sits = Sits(30)  # Widget penghitung squats
        self.run = Runner(total=30, steptime=1.5, size_hint=(0.4, 1))  # Animasi pelari
        self.run.bind(finished=self.run_finished)

        # Menyusun layout: instruksi, counter, dan animasi
        line = BoxLayout()
        vlay = BoxLayout(orientation='vertical', size_hint=(0.3, 1))
        vlay.add_widget(self.lbl_sits)
        line.add_widget(instr)
        line.add_widget(vlay)
        line.add_widget(self.run)

        self.btn = Button(text='Start', size_hint=(0.3, 0.2), pos_hint={'center_x': 0.5})
        self.btn.background_color = btn_color
        self.btn.on_press = self.next

        outer = BoxLayout(orientation='vertical', padding=8, spacing=8)
        outer.add_widget(line)
        outer.add_widget(self.btn)

        self.add_widget(outer)

    def run_finished(self, instance, value):
        """Dipanggil saat animasi sit-up selesai"""
        self.btn.set_disabled(False)
        self.btn.text = 'Continue'
        self.next_screen = True

    def next(self):
        """Mulai animasi sit-up atau pindah ke screen pengukuran denyut kedua"""
        if not self.next_screen:
            self.btn.set_disabled(True)
            self.run.start()
            self.run.bind(value=self.lbl_sits.next)
        else:
            self.manager.current = 'pulse2'

# =============================================
# Screen 4: Pengukuran denyut nadi kedua (P2) dan ketiga (P3)
# Tahapan: hitung denyut → istirahat 30 detik → hitung denyut lagi
# =============================================
class PulseScr2(Screen):
   def __init__(self, **kwargs):
       self.next_screen = False
       self.stage = 0  # Stage 0=hitung P2, 1=istirahat, 2=hitung P3
       super().__init__(**kwargs)

       instr = Label(text=txt_test3)

       line1 = BoxLayout(size_hint=(0.8, None), height='30sp')
       self.lbl_sec = Seconds(15)
       self.lbl_sec.bind(done=self.sec_finished)
       self.lbl1 = Label(text='Count your pulse')

       # Input hasil denyut nadi setelah aktivitas (P2)
       lbl_result1 = Label(text='Result:', halign='right')
       self.in_result1 = TextInput(text='0', multiline=False)

       line1.add_widget(lbl_result1)
       line1.add_widget(self.in_result1)

       # Input hasil denyut nadi setelah istirahat (P3)
       line2 = BoxLayout(size_hint=(0.8, None), height='30sp')
       lbl_result2 = Label(text='Result after rest:', halign='right')
       self.in_result2 = TextInput(text='0', multiline=False)

       self.in_result1.set_disabled(True)
       self.in_result2.set_disabled(True)

       line2.add_widget(lbl_result2)
       line2.add_widget(self.in_result2)

       self.btn = Button(text='Start', size_hint=(0.3, 0.5), pos_hint={'center_x': 0.5})
       self.btn.background_color = btn_color
       self.btn.on_press = self.next

       outer = BoxLayout(orientation='vertical', padding=8, spacing=8)
       outer.add_widget(instr)
       outer.add_widget(self.lbl1)
       outer.add_widget(self.lbl_sec)
       outer.add_widget(line1)
       outer.add_widget(line2)
       outer.add_widget(self.btn)

       self.add_widget(outer)

   def sec_finished(self, *args):
      """Mengatur transisi antar tahap: hitung denyut → istirahat → hitung lagi"""
      if self.stage == 0:
          self.stage = 1
          self.lbl1.text = 'Take a rest'
          self.lbl_sec.restart(30)  # Istirahat 30 detik
          self.in_result1.set_disabled(False)
      elif self.stage == 1:
          self.stage = 2
          self.lbl1.text='Count your pulse'
          self.lbl_sec.restart(15)  # Hitung denyut P3 selama 15 detik
      elif self.stage == 2:
          self.in_result2.set_disabled(False)
          self.btn.set_disabled(False)
          self.btn.text = 'Complete'
          self.next_screen = True

   def next(self):
       """Mulai timer atau validasi input P2/P3 dan pindah ke screen hasil"""
       if not self.next_screen:
            self.btn.set_disabled(True)
            self.lbl_sec.start()
       else:
            global p2, p3
            p2 = check_int(self.in_result1.text)
            p3 = check_int(self.in_result2.text)
            if p2 == False:
                p2 = 0
                self.in_result1.text = str(p2)
            elif p3 == False:
                p3 = 0
                self.in_result2.text = str(p3)
            else:
                self.manager.current = 'result'

# =============================================
# Screen 5: Menampilkan hasil akhir tes Ruffier
# =============================================
class Result(Screen):
   def __init__(self, **kwargs):
       super().__init__(**kwargs)

       self.outer = BoxLayout(orientation='vertical', padding=8, spacing=8)
       self.instr = Label(text = '')
       self.outer.add_widget(self.instr)

       self.add_widget(self.outer)
       self.on_enter = self.before  # Dipanggil setiap kali screen ini ditampilkan

   def before(self):
       """Menghitung dan menampilkan hasil tes Ruffier"""
       global name
       self.instr.text = name + '\n' + test(p1, p2, p3, age)

# =============================================
# Kelas utama aplikasi — mengatur urutan screen
# =============================================
class HeartCheck(App):
   def build(self):
       sm = ScreenManager()
       sm.add_widget(InstrScr(name='instr'))      # 1. Instruksi
       sm.add_widget(PulseScr(name='pulse1'))      # 2. Denyut nadi awal
       sm.add_widget(CheckSits(name='sits'))       # 3. Sit-up
       sm.add_widget(PulseScr2(name='pulse2'))     # 4. Denyut nadi setelah aktivitas
       sm.add_widget(Result(name='result'))         # 5. Hasil tes
       return sm

# Menjalankan aplikasi
app = HeartCheck()
app.run()
