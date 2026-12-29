import base64

EYES = {
    "happy": '<circle cx="-18" cy="-56" r="8" fill="#fff"/><circle cx="18" cy="-56" r="8" fill="#fff"/><circle cx="-16" cy="-54" r="3.5" fill="#12414a"/><circle cx="20" cy="-54" r="3.5" fill="#12414a"/>',
    "cheer": '<path d="M-27 -52 Q-18 -68 -9 -52" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M9 -52 Q18 -68 27 -52" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>',
    "sad": '<circle cx="-18" cy="-56" r="8" fill="#fff"/><circle cx="18" cy="-56" r="8" fill="#fff"/><circle cx="-18" cy="-53" r="3.5" fill="#12414a"/><circle cx="18" cy="-53" r="3.5" fill="#12414a"/><path d="M-18 -46 q-5 9 0 13 q5 -4 0 -13" fill="#7fd6ff"/>',
    "think": '<circle cx="-18" cy="-56" r="8" fill="#fff"/><circle cx="18" cy="-56" r="8" fill="#fff"/><circle cx="-16" cy="-60" r="3.5" fill="#12414a"/><circle cx="20" cy="-60" r="3.5" fill="#12414a"/>',
}

MOUTHS = {
    "happy": '<path d="M-14 -38 Q0 -26 14 -38" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>',
    "cheer": '<path d="M-16 -40 Q0 -14 16 -40 Z" fill="#fff"/>',
    "sad": '<path d="M-14 -30 Q0 -42 14 -30" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>',
    "think": '<line x1="-9" y1="-34" x2="9" y2="-34" stroke="#fff" stroke-width="4" stroke-linecap="round"/>',
}

ARM_STYLE = 'fill="#ffc93c" stroke="#7a4b00" stroke-width="3"'

ARMS = {
    "down": f'<ellipse cx="-56" cy="26" rx="10" ry="18" {ARM_STYLE}/><ellipse cx="56" cy="26" rx="10" ry="18" {ARM_STYLE}/>',
    "up": f'<ellipse cx="-64" cy="0" rx="10" ry="18" transform="rotate(-30 -64 0)" {ARM_STYLE}/><ellipse cx="64" cy="0" rx="10" ry="18" transform="rotate(30 64 0)" {ARM_STYLE}/>',
}


def _house(x, y, wall, roof):
    return (
        f'<rect x="{x}" y="{y}" width="90" height="70" fill="{wall}" stroke="#5a3e2b" stroke-width="3"/>'
        f'<polygon points="{x - 10},{y} {x + 45},{y - 45} {x + 100},{y}" fill="{roof}" stroke="#5a3e2b" stroke-width="3"/>'
        f'<rect x="{x + 35}" y="{y + 30}" width="20" height="40" fill="#8b5a2b"/>'
        f'<rect x="{x + 8}" y="{y + 16}" width="20" height="20" fill="#bfe8ff" stroke="#5a3e2b" stroke-width="2"/>'
        f'<rect x="{x + 62}" y="{y + 16}" width="20" height="20" fill="#bfe8ff" stroke="#5a3e2b" stroke-width="2"/>'
    )


def _tree(x, y):
    return (
        f'<rect x="{x - 6}" y="{y}" width="12" height="40" fill="#8b5a2b"/>'
        f'<circle cx="{x}" cy="{y - 10}" r="30" fill="#3fa34d"/>'
        f'<circle cx="{x - 18}" cy="{y + 5}" r="22" fill="#4cb85a"/>'
        f'<circle cx="{x + 18}" cy="{y + 5}" r="22" fill="#4cb85a"/>'
    )


def _robot(mood):
    arms = ARMS["up"] if mood == "cheer" else ARMS["down"]
    extra = '<text x="46" y="-100" font-size="36" font-weight="bold" fill="#333">?</text>' if mood == "think" else ""
    return (
        '<g transform="translate(400,170)">'
        '<line x1="0" y1="-95" x2="0" y2="-120" stroke="#7a4b00" stroke-width="4"/>'
        '<circle cx="0" cy="-125" r="8" fill="#e63946" stroke="#7a4b00" stroke-width="3"/>'
        + arms +
        '<rect x="-45" y="-8" width="90" height="70" rx="24" fill="#ffc93c" stroke="#7a4b00" stroke-width="3"/>'
        '<ellipse cx="0" cy="30" rx="28" ry="24" fill="#fff3c4"/>'
        '<path d="M0 40 C-16 28 -10 16 0 24 C10 16 16 28 0 40 Z" fill="#ff6b6b"/>'
        '<ellipse cx="-22" cy="66" rx="18" ry="9" fill="#ff9f1c" stroke="#7a4b00" stroke-width="3"/>'
        '<ellipse cx="22" cy="66" rx="18" ry="9" fill="#ff9f1c" stroke="#7a4b00" stroke-width="3"/>'
        '<rect x="-60" y="-95" width="120" height="85" rx="28" fill="#ffc93c" stroke="#7a4b00" stroke-width="3"/>'
        '<rect x="-46" y="-82" width="92" height="58" rx="18" fill="#12414a"/>'
        + EYES[mood] + MOUTHS[mood] +
        '<circle cx="-34" cy="-38" r="6" fill="#ff8fa3" opacity="0.8"/>'
        '<circle cx="34" cy="-38" r="6" fill="#ff8fa3" opacity="0.8"/>'
        + extra +
        '</g>'
    )


def scene_html(mood="happy"):
    if mood not in EYES:
        mood = "happy"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300">'
        '<rect width="800" height="300" fill="#bfe8ff"/>'
        '<circle cx="730" cy="55" r="32" fill="#ffd93d"/>'
        '<ellipse cx="150" cy="60" rx="50" ry="18" fill="#fff"/>'
        '<ellipse cx="185" cy="50" rx="35" ry="16" fill="#fff"/>'
        '<ellipse cx="520" cy="80" rx="55" ry="18" fill="#fff"/>'
        '<ellipse cx="555" cy="70" rx="35" ry="15" fill="#fff"/>'
        '<ellipse cx="400" cy="270" rx="520" ry="60" fill="#7ed67e"/>'
        '<rect x="0" y="235" width="800" height="65" fill="#6cc46c"/>'
        + _house(40, 165, "#ffe4c4", "#e76f51")
        + _house(660, 165, "#d8f3dc", "#457b9d")
        + _tree(185, 195) + _tree(270, 205) + _tree(540, 205) + _tree(625, 195)
        + _robot(mood) +
        '</svg>'
    )
    b64 = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%;border-radius:16px;">'