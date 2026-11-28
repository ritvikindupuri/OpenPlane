"""Draw assets/architecture.svg and render assets/architecture-v2.png (needs rsvg-convert)."""

import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G, T, S = "#9CA3AF", "#111827", "#6B7280"
LOGO = ('<rect x="4" y="4" width="56" height="56" rx="16" fill="#0E7AE6"/><g fill="none" stroke="#fff" stroke-width="4" '
        'stroke-linecap="round"><path d="M32 44a12 12 0 1 1 12-12"/><path d="M32 54a22 22 0 1 1 22-22" opacity="0.55"/></g>'
        '<circle cx="32" cy="32" r="4.5" fill="#fff"/><circle cx="46.5" cy="17.5" r="5" fill="#FFB020"/>')


def node(x, y, n, title, sub, icon, below=False):
    ty, sy = (y + 46, y + 62) if below else (y - 62, y - 46)
    return (f'<circle cx="{x}" cy="{y}" r="26" fill="#F3F4F6"/>{icon}'
            f'<circle cx="{x-38}" cy="{y-20}" r="8" fill="#FDECC8"/><text x="{x-38}" y="{y-17}" font-size="9" '
            f'text-anchor="middle" fill="#92400E" font-weight="600">{n}</text>'
            f'<text x="{x}" y="{ty}" font-size="12" font-weight="700" text-anchor="middle" fill="{T}">{title}</text>'
            f'<text x="{x}" y="{sy}" font-size="10" text-anchor="middle" fill="{S}">{sub}</text>')


def lab(x, y, t, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="10" font-weight="600" text-anchor="{anchor}" fill="#374151">{t}</text>'


def arr(d, dash=False):
    extra = 'stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{G}" stroke-width="1.6" {extra} marker-end="url(#a)"/>'


def person(x, y):
    return f'<circle cx="{x}" cy="{y-6}" r="6" fill="#4B5563"/><path d="M{x-11} {y+12}a11 9 0 0 1 22 0z" fill="#4B5563"/>'


def bot(x, y):
    import base64
    b = base64.b64encode(open(os.path.join(ROOT, "assets", "icon.png"), "rb").read()).decode()
    return f'<image x="{x-20}" y="{y-20}" width="40" height="40" href="data:image/png;base64,{b}"/>'


def term(x, y):
    return (f'<rect x="{x-14}" y="{y-11}" width="28" height="22" rx="3" fill="#111827"/>'
            f'<path d="M{x-8} {y-4}l5 4-5 4M{x+1} {y+5}h7" stroke="#34D399" stroke-width="2" fill="none" stroke-linecap="round"/>')


def globe(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="13" fill="none" stroke="#4B5563" stroke-width="2"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="6" ry="13" fill="none" stroke="#4B5563" stroke-width="1.6"/>'
            f'<path d="M{x-13} {y}h26M{x-11} {y-6}h22M{x-11} {y+6}h22" stroke="#4B5563" stroke-width="1.3"/>')


def cloud(x, y):
    return (f'<path d="M{x-12} {y+8}a7 7 0 0 1 1-14 9 9 0 0 1 17-2 7 7 0 0 1 6 16z" fill="none" stroke="#4B5563" '
            f'stroke-width="2" stroke-linejoin="round"/>')


def doc(x, y):
    return (f'<path d="M{x-10} {y-13}h14l6 6v20h-20z" fill="#fff" stroke="#4B5563" stroke-width="1.6"/>'
            f'<path d="M{x-6} {y-3}h12" stroke="#DC2626" stroke-width="2"/><path d="M{x-6} {y+2}h12" stroke="#F59E0B" stroke-width="2"/>'
            f'<path d="M{x-6} {y+7}h9" stroke="#16A34A" stroke-width="2"/>')


def build():
    X1, X2, X3, X4, Y1, Y2 = 120, 350, 600, 880, 150, 330
    body = [
        f'<text x="500" y="34" font-size="18" font-weight="700" text-anchor="middle" fill="{T}">How OpenPlane works</text>',
        node(X1, Y1, 1, "You", "Security or platform team", person(X1, Y1)),
        node(X2, Y1, 2, "OpenPlane", "Grok Bot: checks, reports, fixes", bot(X2, Y1)),
        node(X3, Y1, 3, "Box computer", "curl, nmap, openssl, cloud CLIs", term(X3, Y1)),
        node(X4, Y1, 4, "Your internet-facing hosts", "Docker, Kubernetes, kubelet, etcd, registry", globe(X4, Y1)),
        node(X4, Y2, 5, "Cloud settings", "EKS, AKS, GKE, firewall rules", cloud(X4, Y2), below=True),
        node(X2, Y2, 6, "Report", "Verdict, ranked findings, fixes", doc(X2, Y2), below=True),
        arr(f"M{X1+34} {Y1-8}H{X2-36}"), lab(222, Y1 - 15, "Picks targets, approves fixes"),
        arr(f"M{X2-8} {Y1+34}V{Y1+48}H{X1}V{Y1+36}"), lab((X1 + X2) / 2 - 10, Y1 + 62, "Delivers the report and live fix steps"),
        arr(f"M{X2+34} {Y1-8}H{X3-36}"), lab((X2 + X3) / 2, Y1 - 15, "Runs the checks"),
        arr(f"M{X3+34} {Y1-8}H{X4-36}"), lab((X3 + X4) / 2, Y1 - 15, "Read-only checks from outside"),
        arr(f"M{X3+26} {Y1+14}Q{X3+120} {Y1+40} {X4-34} {Y1+14}", True), lab((X3 + X4) / 2 + 20, Y1 + 52, "Applies a fix (only after your yes)"),
        arr(f"M{X3+20} {Y1+24}L{X4-34} {Y2-12}"), lab(X3 + 150, Y2 - 48, "Reads settings (read-only)"),
        arr(f"M{X3-10} {Y1+34}V{Y2}H{X2+36}"), lab(X3 - 20, Y2 - 12, "Writes the findings", "end"),
        arr(f"M{X2} {Y2-34}V{Y1+36}"), lab(X2 + 10, Y1 + 105, "Sends the findings", "start"),
    ]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 430" font-family="Inter, Helvetica, Arial, sans-serif">'
            f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{G}"/></marker></defs>'
            f'<rect width="1000" height="430" fill="#fff"/>{"".join(body)}</svg>\n')


if __name__ == "__main__":
    svg = os.path.join(ROOT, "assets", "architecture.svg")
    with open(svg, "w") as fh:
        fh.write(build())
    subprocess.run(["rsvg-convert", "-w", "3000", svg, "-o", os.path.join(ROOT, "assets", "architecture-v2.png")], check=True)
    print("wrote assets/architecture.svg and assets/architecture-v2.png")
