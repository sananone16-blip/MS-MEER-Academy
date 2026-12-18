"""Handwriting photos and project uploads (stored in Firestore, no paid Storage needed).

students/{uid}/handwriting/{day}   -> {"image": bytes, "date": "dd-mm-yyyy"}
students/{uid}/project_shots/{n}   -> {"image": bytes, "date": "dd-mm-yyyy"}   (screenshot of the output)
Project code itself stays in students/{uid}.projects35.{n} (the certificate check uses it).
"""
import io

import streamlit as st
from firebase_admin import firestore
from PIL import Image, ImageOps

import auth
import security
from i18n import tr

MAX_UPLOAD = 8 * 1024 * 1024   # biggest picture the student may select
MAX_STORED = 700 * 1024        # Firestore documents are limited to 1 MiB, stay below that
MAX_CODE_FILE = 100 * 1024     # .py upload
_PIXELS = 40_000_000


def pack_image(file):
    """Check that the file is really a JPEG/PNG picture and shrink it. Returns JPEG bytes."""
    if file.size > MAX_UPLOAD:
        raise ValueError(tr("Picture is too big (maximum 8 MB).", "تصویر بہت بڑی ہے (زیادہ سے زیادہ 8 MB)۔"))
    Image.MAX_IMAGE_PIXELS = _PIXELS  # refuse "decompression bomb" pictures
    probe = Image.open(file)
    if probe.format not in ("JPEG", "PNG"):
        raise ValueError(tr("Only JPG or PNG pictures are allowed.", "صرف JPG یا PNG تصویر قبول ہے۔"))
    probe.verify()
    file.seek(0)
    img = ImageOps.exif_transpose(Image.open(file))
    if img.mode in ("RGBA", "LA", "P"):  # PNG with transparency -> white background
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, "white")
        background.paste(img, mask=img.split()[-1])
        img = background
    else:
        img = img.convert("RGB")
    side, quality = 1600, 80
    while True:
        work = img.copy()
        work.thumbnail((side, side), Image.LANCZOS)
        out = io.BytesIO()
        work.save(out, "JPEG", quality=quality, optimize=True)
        if out.tell() <= MAX_STORED or (side <= 700 and quality <= 50):
            return out.getvalue()
        side, quality = int(side * 0.85), max(50, quality - 8)


def _doc(uid, folder, key):
    return auth.db().collection("students").document(uid).collection(folder).document(str(key))


def load(uid, folder, key):
    """Returns {"image": bytes, "date": str} or None."""
    snap = _doc(uid, folder, key).get()
    return snap.to_dict() if snap.exists else None


_LISTS = {"handwriting": "hw35", "project_shots": "shots35", "final_project_shots": "fpshots35"}  # list of days / projects that have a picture


def save(uid, folder, key, jpeg):
    _doc(uid, folder, key).set({"image": jpeg, "date": auth.today().strftime("%d-%m-%Y")})
    auth.db().collection("students").document(uid).update({_LISTS[folder]: firestore.ArrayUnion([int(key)])})


def picture_box(uid, folder, key, label, widget_key):
    """File picker + preview for one picture. Returns True when the student has a saved picture."""
    saved = load(uid, folder, key)
    if saved:
        st.image(saved["image"], caption=tr(f"Uploaded on {saved['date']}", f"اپ لوڈ کی تاریخ: {saved['date']}"),
                 width=420)
    file = st.file_uploader(label if not saved else tr("Replace picture", "تصویر بدلیں"),
                            type=["jpg", "jpeg", "png"], key=widget_key)
    if file is not None:
        try:
            jpeg = pack_image(file)
        except Exception as error:
            st.error(str(error) if isinstance(error, ValueError) and error.args else
                     tr("This file is not a valid picture.", "یہ فائل درست تصویر نہیں ہے۔"))
            return bool(saved)
        st.image(jpeg, width=420)
        if st.button(tr("Save picture", "تصویر محفوظ کریں"), key=widget_key + "_save", type="primary"):
            save(uid, folder, key, jpeg)
            st.success(tr("Picture saved.", "تصویر محفوظ ہو گئی۔"))
            st.rerun()
    return bool(saved)


def read_code_file(file, max_len=5000):
    """Text of an uploaded .py file as (code, error)."""
    if file.size > MAX_CODE_FILE:
        return "", tr("File is too big (maximum 100 KB).", "فائل بہت بڑی ہے (زیادہ سے زیادہ 100 KB)۔")
    try:
        text = file.getvalue().decode("utf-8-sig")
    except UnicodeDecodeError:
        return "", tr("The file must be a plain text .py file (UTF-8).", "فائل سادہ ٹیکسٹ .py (UTF-8) ہونی چاہیے۔")
    return security.clean(text, max_len, multiline=True, code=True, label=tr("Code", "کوڈ"))
