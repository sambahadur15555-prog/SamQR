import os
import json
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivy.utils import platform
from PIL import Image
from pyzbar.pyzbar import decode

class SamQRApp(App):
    def build(self):
        self.root_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # शीर्षक
        title = Label(
            text="SamQR - Scanner & Analyzer",
            font_size='20sp',
            size_hint_y=None,
            height=50,
            bold=True
        )
        self.root_layout.add_widget(title)
        
        # बटनहरू (Gallery र Clear)
        btn_layout = BoxLayout(size_hint_y=None, height=60, spacing=10)
        
        btn_gallery = Button(text="ग्यालरीबाट QR छान्नुहोस्", background_color=(0.1, 0.6, 0.3, 1))
        btn_gallery.bind(on_press=self.open_gallery)
        
        btn_clear = Button(text="सफा गर्नुहोस् (Clear)", background_color=(0.8, 0.2, 0.2, 1))
        btn_clear.bind(on_press=self.clear_result)
        
        btn_layout.add_widget(btn_gallery)
        btn_layout.add_widget(btn_clear)
        self.root_layout.add_widget(btn_layout)
        
        # नतिजा देखाउने ठाउँ (Scrollable)
        scroll = ScrollView()
        self.result_label = Label(
            text="QR कोड स्क्यान गर्न माथिको बटन थिच्नुहोस्...\n\n(यसले Link, WiFi, Text र JSON structure देखाउँछ)",
            size_hint_y=None,
            halign='left',
            valign='top',
            markup=True
        )
        self.result_label.bind(texture_size=self.result_label.setter('size'))
        self.result_label.bind(width=lambda *x: setattr(self.result_label, 'text_size', (self.result_label.width, None)))
        
        scroll.add_widget(self.result_label)
        self.root_layout.add_widget(scroll)
        
        return self.root_layout

    def open_gallery(self, instance):
        if platform == 'android':
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE, Permission.CAMERA])
            
        content = BoxLayout(orientation='vertical')
        start_path = '/sdcard/DCIM' if os.path.exists('/sdcard/DCIM') else os.path.expanduser('~')
        filechooser = FileChooserIconView(path=start_path, filters=['*.png', '*.jpg', '*.jpeg', '*.webp'])
        content.add_widget(filechooser)
        
        btn_box = BoxLayout(size_hint_y=None, height=50)
        btn_select = Button(text="स्क्यान गर्नुहोस्")
        btn_cancel = Button(text="रद्द गर्नुहोस्")
        btn_box.add_widget(btn_select)
        btn_box.add_widget(btn_cancel)
        content.add_widget(btn_box)
        
        popup = Popup(title="QR फोटो छान्नुहोस्", content=content, size_hint=(0.95, 0.9))
        
        def select_file(btn):
            if filechooser.selection:
                self.scan_image(filechooser.selection[0])
                popup.dismiss()
                
        btn_select.bind(on_press=select_file)
        btn_cancel.bind(on_press=popup.dismiss)
        popup.open()

    def scan_image(self, img_path):
        try:
            img = Image.open(img_path)
            decoded_objects = decode(img)
            
            if not decoded_objects:
                self.result_label.text = "[color=ff5555]यस फोटोमा कुनै QR कोड फेला परेन![/color]"
                return
                
            output = ""
            for i, obj in enumerate(decoded_objects, 1):
                raw_data = obj.data.decode('utf-8', errors='replace')
                qr_type = obj.type
                structure = self.analyze_structure(raw_data)
                
                output += f"[b][color=00ffcc]=== QR #{i} ===[/color][/b]\n"
                output += f"[b]Type:[/b] {qr_type}\n"
                output += f"[b]Format/Structure:[/b] {structure}\n"
                output += f"[b]Full Data/Link:[/b]\n{raw_data}\n\n"
                
            self.result_label.text = output
        except Exception as e:
            self.result_label.text = f"[color=ff5555]Error: {str(e)}[/color]"

    def analyze_structure(self, data):
        if data.startswith(('http://', 'https://')):
            return "Website / URL Link"
        elif data.startswith('WIFI:'):
            return "WiFi Network Credentials"
        elif data.startswith('BEGIN:VCARD'):
            return "Contact Card (vCard)"
        elif data.startswith('mailto:'):
            return "Email Address"
        elif data.startswith('tel:'):
            return "Phone Number"
        else:
            try:
                json.loads(data)
                return "JSON Structured Data"
            except:
                return "Plain Text / Raw Information"

    def clear_result(self, instance):
        self.result_label.text = "सफा गरियो। नयाँ QR छान्नुहोस्..."

if __name__ == '__main__':
    SamQRApp().run()
