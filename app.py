import io
import base64
from flask import Flask, render_template, request
import qrcode
from PIL import Image

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    qr_b64 = None
    
    if request.method == 'POST':
        # 1. Obtener datos del formulario HTML
        url_destino = request.form.get('url', 'https://agcorebox.crisomdev.com')
        color_qr = request.form.get('color', '#000000') # Negro por defecto si falla
        archivo_logo = request.files.get('logo')

        # 2. Configuración del QR (Tu lógica original)
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H, # H = Alta (importante si pones logo)
            box_size=10,
            border=4,
        )
        
        qr.add_data(url_destino)
        qr.make(fit=True)

        # 3. Crear la imagen base con el color elegido por el usuario
        # Convertimos a RGBA para manejar transparencias mejor si el logo las tiene
        img_qr = qr.make_image(fill_color=color_qr, back_color="white").convert('RGBA')

        # 4. Procesar el Logo (si el usuario subió uno)
        if archivo_logo and archivo_logo.filename != '':
            try:
                # Abrimos la imagen directamente desde la memoria (sin guardarla en disco)
                logo = Image.open(archivo_logo)
                
                # Convertir logo a RGBA para asegurar compatibilidad
                logo = logo.convert("RGBA")

                # Calcular tamaños (Tu lógica original conservada)
                basewidth = 100 
                wpercent = (basewidth / float(logo.size[0]))
                hsize = int((float(logo.size[1]) * float(wpercent)))
                logo = logo.resize((basewidth, hsize), Image.Resampling.LANCZOS)

                # Calcular posición central
                pos = ((img_qr.size[0] - logo.size[0]) // 2,
                       (img_qr.size[1] - logo.size[1]) // 2)

                # Pegar logo (usando el mismo logo como máscara para respetar transparencias)
                img_qr.paste(logo, pos, mask=logo)
                
            except Exception as e:
                print(f"Error al procesar el logo: {e}")
                # Si falla el logo, se genera el QR sin él

        # 5. Guardar en memoria (Buffer) para mostrar en web
        img_io = io.BytesIO()
        img_qr.save(img_io, 'PNG')
        img_io.seek(0)
        
        # Convertir a base64 para incrustar en HTML
        qr_b64 = base64.b64encode(img_io.getvalue()).decode('utf-8')

    return render_template('index.html', qr_image=qr_b64)

if __name__ == '__main__':
    # Modo debug activado para que veas cambios al instante
    app.run(debug=True, port=5000)