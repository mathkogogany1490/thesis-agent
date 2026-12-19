import json
import uuid
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps
from streamlit_drawable_canvas import boxes_to_drawing, st_canvas

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
IMAGES = DATA / "images"
LABELS = DATA / "labels"
NAMES = DATA / "labels.json"
PANEL = 520
for folder in (DATA, IMAGES, LABELS):
    folder.mkdir(parents=True, exist_ok=True)


def load_names():
    if not NAMES.exists():
        return []
    return json.loads(NAMES.read_text(encoding="utf-8"))


def save_names(names):
    NAMES.write_text(json.dumps(names, ensure_ascii=False, indent=2), encoding="utf-8")


def fit(image, max_width=340, max_height=300):
    scale = min(max_width / image.width, max_height / image.height, 1)
    if scale == 1:
        return image
    return image.resize((int(image.width * scale), int(image.height * scale)))


def yolo_path(filename):
    return LABELS / f"{Path(filename).stem}.txt"


def read_yolo(filename):
    path = yolo_path(filename)
    if not path.exists():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_yolo(filename, lines):
    path = yolo_path(filename)
    if lines:
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif path.exists():
        path.unlink()


def lines_to_drawing(lines, names, width, height):
    boxes = []
    for line in lines:
        parts = line.split()
        if len(parts) != 5:
            continue
        index = int(parts[0])
        if index < 0 or index >= len(names):
            continue
        x, y, w, h = map(float, parts[1:])
        boxes.append({
            "label": names[index],
            "left": (x - w / 2) * width,
            "top": (y - h / 2) * height,
            "width": w * width,
            "height": h * height,
        })
    return boxes_to_drawing(
        boxes,
        stroke_color="#ff3300",
        stroke_width=2,
        fill_color="rgba(255, 80, 0, 0.25)",
    )


def drawing_to_lines(boxes, names, width, height):
    index = {name: number for number, name in enumerate(names)}
    lines = []
    for box in boxes:
        name = (box.get("label") or "").strip()
        if name not in index or box["width"] < 2 or box["height"] < 2:
            continue
        x = (box["left"] + box["width"] / 2) / width
        y = (box["top"] + box["height"] / 2) / height
        w = box["width"] / width
        h = box["height"] / height
        values = [min(1.0, max(0.0, value)) for value in (x, y, w, h)]
        lines.append(f"{index[name]} " + " ".join(f"{value:.6f}" for value in values))
    return lines


def names_for_boxes(names, boxes):
    draft = list(names)
    for box in boxes:
        label = (box.get("label") or "").strip()
        if label and label not in draft:
            draft.append(label)
    return draft


def remember_drawing(filename, names, width, height):
    st.session_state["drawing_for"] = filename
    st.session_state["drawing"] = lines_to_drawing(read_yolo(filename), names, width, height)
    st.session_state["rev"] = st.session_state.get("rev", 0) + 1


def box_text(line, names):
    class_id = int(line.split()[0])
    if 0 <= class_id < len(names):
        return names[class_id]
    return "?"


def delete_photo(filename):
    image = IMAGES / filename
    label = yolo_path(filename)
    if image.exists():
        image.unlink()
    if label.exists():
        label.unlink()
    if st.session_state.get("image_file") == filename:
        st.session_state["image_file"] = None
        st.session_state["drawing_for"] = None


st.set_page_config(page_title="YOLO 라벨", layout="wide")
st.markdown(
    "<style>.block-container {padding-top: 5rem; padding-bottom: 0.6rem;}</style>",
    unsafe_allow_html=True,
)

upload_col, name_col = st.columns(2)
with upload_col:
    uploaded = st.file_uploader("사진 업로드", type=["jpg", "jpeg", "png"])
with name_col:
    names_now = load_names()
    picked_name = st.selectbox("기존 라벨", names_now) if names_now else None
    typed_name = st.text_input("라벨 이름", placeholder="새 이름. 비우면 기존 라벨을 씁니다")
    if typed_name.strip():
        label_name = typed_name.strip()
    elif picked_name:
        label_name = picked_name
    else:
        label_name = ""

if uploaded is not None and st.session_state.get("upload_name") != uploaded.name:
    image = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
    stored = f"{uuid.uuid4().hex}.jpg"
    image.save(IMAGES / stored, quality=95)
    st.session_state["image_file"] = stored
    st.session_state["upload_name"] = uploaded.name
    st.session_state["drawing_for"] = None
    st.rerun()

saved = sorted(path.name for path in IMAGES.glob("*.jpg"))
filename = st.session_state.get("image_file")
if filename not in saved:
    filename = None
    st.session_state["image_file"] = None

names = load_names()
boxes = []
live_lines = []
saved_lines = []
shown = None
photo_col, view_col, action_col = st.columns(3, vertical_alignment="top")

with photo_col:
    st.markdown("**올린 사진**")
    with st.container(height=PANEL, border=True):
        if not saved:
            st.caption("업로드한 사진이 없습니다.")
        for number, name in enumerate(saved, start=1):
            title = f"사진 {number}" + (" · 보는 중" if name == filename else "")
            see, remove = st.columns([3, 1])
            if see.button(title, key=f"open-{name}", width="stretch"):
                st.session_state["image_file"] = name
                st.session_state["drawing_for"] = None
                st.rerun()
            if remove.button("삭제", key=f"rm-{name}", width="stretch"):
                delete_photo(name)
                st.rerun()

with view_col:
    st.markdown("**사진 보기**")
    with st.container(height=PANEL, border=True):
        if not filename:
            st.info("왼쪽에서 사진을 고르세요.")
        else:
            shown = fit(Image.open(IMAGES / filename).convert("RGB"))
            if st.session_state.get("drawing_for") != filename:
                remember_drawing(filename, names, shown.width, shown.height)
            canvas = st_canvas(
                fill_color="rgba(255, 80, 0, 0.25)",
                stroke_width=2,
                stroke_color="#ff3300",
                background_image=shown,
                update_streamlit=True,
                height=shown.height,
                width=shown.width,
                drawing_mode="labeled_rect",
                label=label_name.strip(),
                initial_drawing=st.session_state["drawing"],
                key=f"canvas-{filename}",
                disabled=not label_name.strip(),
            )
            boxes = canvas.boxes if canvas.json_data is not None else []
            draft_names = names_for_boxes(names, boxes)
            live_lines = drawing_to_lines(boxes, draft_names, shown.width, shown.height)
            saved_lines = read_yolo(filename)
            if live_lines and live_lines == saved_lines:
                st.success(f"등록되었습니다. 박스 {len(saved_lines)}개")
            elif live_lines:
                st.warning(f"등록 전입니다. 화면에 박스 {len(live_lines)}개")
            elif saved_lines:
                st.success(f"등록되었습니다. 박스 {len(saved_lines)}개")
            else:
                st.info("등록 전입니다.")

with action_col:
    st.markdown("**수정·삭제할 박스**")
    with st.container(height=PANEL, border=True, vertical_alignment="center"):
        picked = None
        if saved_lines:
            picked = st.selectbox(
                "박스",
                range(len(saved_lines)),
                format_func=lambda i: f"{i}  {box_text(saved_lines[i], names)}",
                key=f"picked-{filename}-{st.session_state.get('rev', 0)}",
            )
        else:
            st.caption("등록된 박스가 없습니다.")
        st.button("라벨링 등록", type="primary", width="stretch", disabled=not live_lines or shown is None, key="register")
        st.button("수정", width="stretch", disabled=picked is None or not label_name.strip(), key="edit")
        st.button("삭제", width="stretch", disabled=picked is None, key="delete")

if st.session_state.get("register") and live_lines and shown is not None:
    names = names_for_boxes(names, boxes)
    save_names(names)
    write_yolo(filename, drawing_to_lines(boxes, names, shown.width, shown.height))
    remember_drawing(filename, names, shown.width, shown.height)
    st.rerun()
if st.session_state.get("edit") and picked is not None and label_name.strip() and shown is not None:
    changed = label_name.strip()
    if changed not in names:
        names.append(changed)
        save_names(names)
    parts = saved_lines[picked].split()
    parts[0] = str(names.index(changed))
    saved_lines[picked] = " ".join(parts)
    write_yolo(filename, saved_lines)
    remember_drawing(filename, names, shown.width, shown.height)
    st.rerun()
if st.session_state.get("delete") and picked is not None and shown is not None:
    del saved_lines[picked]
    write_yolo(filename, saved_lines)
    remember_drawing(filename, names, shown.width, shown.height)
    st.rerun()