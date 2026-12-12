"""Hand-drawn 24px stroke icons, one per project domain."""

PATHS = {
    "flask": '<path d="M9 3h6M10 3v6L4.5 18.5A1.6 1.6 0 0 0 5.9 21h12.2a1.6 1.6 0 0 0 1.4-2.5L14 9V3"/><path d="M7.2 15h9.6"/><circle cx="10" cy="18" r=".6"/><circle cx="13.5" cy="17" r=".6"/>',
    "sigma": '<path d="M18 7V4H6l6 8-6 8h12v-3"/>',
    "book": '<path d="M2 5h6a4 4 0 0 1 4 4v12a3 3 0 0 0-3-3H2z"/><path d="M22 5h-6a4 4 0 0 0-4 4v12a3 3 0 0 1 3-3h7z"/>',
    "stethoscope": '<path d="M5 3v6a5 5 0 0 0 10 0V3"/><path d="M10 14v2a5 5 0 0 0 10 0v-2"/><circle cx="20" cy="12" r="2"/><path d="M4 3h2M14 3h2"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01M11 7.5h6M11 16.5h6"/>',
    "globe-hist": '<path d="M3 21h18M4 10h16M12 3l9 5H3z"/><path d="M6 10v8M10 10v8M14 10v8M18 10v8"/>',
    "card-pulse": '<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M2 12h5l2-3 3 6 2-3h8"/>',
    "router": '<path d="M2 9a15 15 0 0 1 20 0M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0"/><circle cx="12" cy="19.5" r="1"/>',
    "calendar-check": '<rect x="3" y="4" width="18" height="17" rx="3"/><path d="M8 2v4M16 2v4M3 10h18M9 15.5l2 2 4-4"/>',
    "church": '<path d="M12 2v4M10 4h4M12 6l6 5v10H6V11z"/><path d="M10 21v-4a2 2 0 0 1 4 0v4M2 21h20"/>',
    "ledger": '<path d="M5 3h12a2 2 0 0 1 2 2v16H7a2 2 0 0 1-2-2z"/><path d="M5 17a2 2 0 0 1 2-2h12M9 7h6M9 11h4"/>',
    "compass": '<circle cx="12" cy="5" r="2"/><path d="M11 7 6 21M13 7l5 14M8 15h8"/>',
    "school": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>',
    "gold": '<path d="M3 20l2.2-6h5.6L13 20zM11 20l2.2-6h5.6L21 20zM7 13l2.2-6h5.6L17 13z"/><path d="M19 4l.6 1.4L21 6l-1.4.6L19 8l-.6-1.4L17 6l1.4-.6z"/>',
    "dna": '<path d="M7 3c0 7 10 11 10 18M17 3c0 7-10 11-10 18M8.5 7h7M8.5 17h7"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-2.9-5.4 2.9 1.1-6L3.2 9.4l6.1-.8z"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.8 7L4 20l1.1-4.6A8 8 0 1 1 21 12Z"/><path d="M8.5 11h7M8.5 14h4"/>',
    "devices": '<rect x="2" y="4" width="14" height="11" rx="2"/><path d="M6 19h6"/><rect x="16" y="9" width="6" height="11" rx="1.5"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7"/>',
}


def icon(name, cls="ico"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{PATHS[name]}</svg>')
