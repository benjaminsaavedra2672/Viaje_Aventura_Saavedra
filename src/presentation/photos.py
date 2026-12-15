from pathlib import Path
from hashlib import sha256
from PIL import Image,ImageOps
from urllib.request import urlopen
from io import BytesIO
from threading import Thread
from queue import Queue,Empty
from PIL import ImageTk
ROOT=Path(__file__).resolve().parents[2]
URLS={'Escapada a Mendoza':'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=900&q=85','Aventura Argentina':'https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=900&q=85','Ruta de Sudamérica':'https://images.unsplash.com/photo-1483729558449-99ef09a8c325?w=900&q=85'}
def photo_path(name): return ROOT/'assets'/('package_'+sha256(name.encode()).hexdigest()[:16]+'.jpg')
def save_photo(name,path):
    with Image.open(path) as im: ImageOps.fit(im.convert('RGB'),(900,420)).save(photo_path(name),quality=90)

def package_photo(name, index):
    path = photo_path(name)

    # 1. Intentar cargar la imagen descargada
    try:
        if path.exists():
            return Image.open(path).convert("RGB")

        # 2. Buscar una imagen alternativa
        fallback = ROOT / 'assets' / f'landscape{index % 3}.png'

        if fallback.exists():
            return Image.open(fallback).convert("RGB")

        # 3. Si no existe ninguna imagen, devolver None
        return None

    except (FileNotFoundError, OSError):
        return None

def load_online(label,name,size):
    if photo_path(name).exists() or name not in URLS:return
    q=Queue()
    def worker():
        try:
            with urlopen(URLS[name],timeout=10) as response:data=response.read(5000001)
            if len(data)>5000000:return
            with Image.open(BytesIO(data)) as im: result=ImageOps.fit(im.convert('RGB'),(900,420))
            if not photo_path(name).exists():result.save(photo_path(name),quality=90)
            q.put(result)
        except Exception:pass
    thread=Thread(target=worker,daemon=True);thread.start()
    def poll():
        if not label.winfo_exists():return
        try:im=q.get_nowait()
        except Empty:
            if thread.is_alive():label.after(150,poll)
            return
        label.photo=ImageTk.PhotoImage(ImageOps.fit(im,size));label.configure(image=label.photo)
    label.after(150,poll)
