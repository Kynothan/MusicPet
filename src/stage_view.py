"""Stage view layout & rendering helpers extracted from MusicPetApp."""

from __future__ import annotations

import math
from typing import Any, Tuple

import pygame

from .audio_engine import AudioFrame, PetAudioSignal
from .i18n import t
from .settings import PetConfig, clamp
from .themes import get_pet_ui_color, get_theme
from .ui import (
    Button,
    draw_themed_rect,
    lerp_color,
    truncate_text,
)


def layout_stage_buttons(app: Any) -> None:
    """Compute responsive button geometry for the Stage header and 4-row bottom dock."""
    w, h = app.stage_size
    dock_top = h - 224
    inner_x = 34
    inner_w = w - 68

    # Header pills right-aligned
    app.btn_bureau.rect = pygame.Rect(w - 94, 16, 74, 30)
    app.btn_obs.rect = pygame.Rect(app.btn_bureau.rect.left - 62, 16, 54, 30)
    app.btn_demo.rect = pygame.Rect(app.btn_obs.rect.left - 74, 16, 66, 30)
    app.btn_pin.rect = pygame.Rect(app.btn_demo.rect.left - 80, 16, 72, 30)
    app.btn_settings.rect = pygame.Rect(app.btn_pin.rect.left - 90, 16, 82, 30)
    app.btn_update.rect = pygame.Rect(app.btn_settings.rect.left - 84 - 102, 16, 94, 30)

    # Row 1: Source + Refresh
    app.btn_refresh.rect = pygame.Rect(inner_x + inner_w - 34, dock_top + 16, 34, 34)
    app.btn_source.rect = pygame.Rect(inner_x, dock_top + 16, inner_w - 42, 34)

    # Row 2: Pet selector tabs (1..6)
    th = get_theme()
    n = max(1, len(app.settings.pets))
    gap = 8
    tab_w = (inner_w - gap * (n - 1)) // n
    app.pet_tab_buttons = []
    for i, cfg in enumerate(app.settings.pets):
        tx = inner_x + i * (tab_w + gap)
        p_col = get_pet_ui_color(i, cfg.color)
        if th.retro_bevel:
            accent_bg = p_col
        elif th.pet_palette:
            accent_bg = th.btn_active
        else:
            accent_bg = lerp_color(th.btn_bg, p_col, 0.36 if not th.is_light else 0.50)
        app.pet_tab_buttons.append(Button(pygame.Rect(tx, dock_top + 60, tab_w, 36), cfg.name, accent=accent_bg))

    # Row 3: < | Galerie | > | + Sprite Perso | Masquer
    row3_y = dock_top + 106
    app.btn_prev_mascot.rect = pygame.Rect(inner_x, row3_y, 38, 34)
    gal_w = max(160, inner_w - 38 - 38 - 134 - 94 - 32)
    app.btn_gallery.rect = pygame.Rect(app.btn_prev_mascot.rect.right + 8, row3_y, gal_w, 34)
    app.btn_next_mascot.rect = pygame.Rect(app.btn_gallery.rect.right + 8, row3_y, 38, 34)
    app.btn_custom.rect = pygame.Rect(app.btn_next_mascot.rect.right + 8, row3_y, 134, 34)
    app.btn_hide.rect = pygame.Rect(app.btn_custom.rect.right + 8, row3_y, 94, 34)

    # Row 4: Click-Through toggle + Recentrer + Random + Info
    row4_y = dock_top + 150
    app.btn_click_through.rect = pygame.Rect(inner_x, row4_y, 186, 32)
    app.btn_recenter.rect = pygame.Rect(app.btn_click_through.rect.right + 8, row4_y, 96, 32)
    app.btn_random.rect = pygame.Rect(inner_x + inner_w - 110, row4_y, 110, 32)


def draw_pet_badge(
    screen: pygame.Surface,
    cfg: PetConfig,
    cx: int,
    top_y: int,
    sig: PetAudioSignal,
    selected: bool,
    num_pets: int,
    audio_mode: str,
    font_small_bold: pygame.font.Font,
    pet_idx: int = 0,
) -> pygame.Rect:
    """Draw the compact floor badge (name/band + live energy meter) underneath a Stage pet."""
    th = get_theme()
    p_col = get_pet_ui_color(pet_idx, cfg.color)
    bw = 112 if num_pets <= 4 else 94
    rect = pygame.Rect(cx - bw // 2, top_y, bw, 32)
    bg = th.badge_selected_bg if selected else th.badge_bg
    border = p_col if selected else th.panel_border
    draw_themed_rect(
        screen,
        rect,
        bg,
        border,
        border_radius=8,
        border_width=2 if selected else 1,
        sunken=selected and th.retro_bevel,
    )

    if audio_mode == "per_pet":
        short_src = cfg.source_label
        for pfx in ("prefix_window_audio", "prefix_window", "prefix_audio_pc", "prefix_input"):
            short_src = short_src.replace(t(pfx) + " ", "")
        hz_lbl = short_src if short_src else f"{cfg.name} ({t('badge_global_suffix')})"
    else:
        hz_lbl = f"{cfg.name} ({int(cfg.freq_min)}-{int(cfg.freq_max)})"

    sel_lbl_col = lerp_color(p_col, th.text_main, 0.35) if th.is_light else p_col
    lbl = font_small_bold.render(
        truncate_text(font_small_bold, hz_lbl, bw - 12),
        True,
        sel_lbl_col if selected else th.text_main,
    )
    screen.blit(lbl, (rect.left + 6, rect.top + 3))

    bar_bg = pygame.Rect(rect.left + 6, rect.top + 21, rect.width - 12, 5)
    pygame.draw.rect(screen, th.track_bg, bar_bg, border_radius=0 if th.retro_bevel else 3)
    fill_w = max(0, int(bar_bg.width * clamp(sig.energy, 0.0, 1.0)))
    if fill_w > 0:
        pygame.draw.rect(
            screen,
            p_col,
            (bar_bg.left, bar_bg.top, fill_w, bar_bg.height),
            border_radius=0 if th.retro_bevel else 3,
        )
    return rect


def _draw_stage_header(app: Any, audio: AudioFrame, max_flash: float, mouse_pos: Tuple[int, int]) -> None:
    th = get_theme()
    if th.retro_bevel:
        # Classic Windows 95 beveled bar + navy titlebar strip across the top of the Stage window
        w = app.stage_size[0]
        bar = pygame.Rect(8, 10, w - 16, 42)
        draw_themed_rect(app.screen, bar, th.panel_bg, th.panel_border, border_radius=0)
        title_strip = pygame.Rect(bar.left + 5, bar.top + 5, 134, bar.height - 10)
        pygame.draw.rect(app.screen, th.btn_active, title_strip)
        title = app.fonts["title"].render("MusicPet", True, th.text_on_accent)
        app.screen.blit(title, (title_strip.left + 10, title_strip.centery - title.get_height() // 2))
        dot_col = lerp_color(
            (160, 180, 220), (255, 255, 0) if audio.beat else (0, 255, 255), min(1.0, audio.volume + max_flash)
        )
        pygame.draw.circle(app.screen, dot_col, (title_strip.right - 14, title_strip.centery), int(5 + max_flash * 3))
    else:
        title = app.fonts["title"].render("MusicPet", True, th.text_main)
        app.screen.blit(title, (24, 16))
        dot_r = int(5 + max_flash * 4)
        dot_col = lerp_color(
            th.panel_border, th.accent_pink if audio.beat else th.accent_cyan, min(1.0, audio.volume + max_flash)
        )
        pygame.draw.circle(app.screen, dot_col, (128, 30), dot_r)

    bpm_text = t("bpm_format", bpm=int(round(audio.bpm))) if audio.bpm >= 30 else t("bpm_none")
    bpm_rect = pygame.Rect(app.btn_settings.rect.left - 84, 16, 76, 30)
    draw_themed_rect(
        app.screen,
        bpm_rect,
        th.input_bg if th.retro_bevel else th.panel_bg,
        lerp_color(th.panel_border, th.accent_cyan, max_flash),
        border_radius=9,
        sunken=th.retro_bevel,
    )
    bpm_surf = app.fonts["bold"].render(bpm_text, True, th.accent_cyan if audio.bpm >= 30 else th.text_muted)
    app.screen.blit(bpm_surf, bpm_surf.get_rect(center=bpm_rect.center))

    if app._stage_update_visible():
        ust = app.updater.state
        uinfo = app.updater.available_update
        if ust in ("downloading", "verifying"):
            app.btn_update.label = t("btn_update_dl", pct=int(round(app.updater.progress * 100)))
            app.btn_update.accent = (44, 128, 152)
        elif ust == "ready" and uinfo is not None:
            app.btn_update.label = t("btn_update_install", ver=uinfo.version)
            app.btn_update.accent = (34, 156, 84)
        else:
            app.btn_update.label = t("btn_update_avail", ver=uinfo.version if uinfo else "")
            app.btn_update.accent = (34, 156, 84)
        app.btn_update.active = True
        uw = max(84, min(116, app.fonts["small_bold"].size(app.btn_update.label)[0] + 20))
        app.btn_update.rect = pygame.Rect(bpm_rect.left - 8 - uw, 16, uw, 30)
        if app.btn_update.rect.left > 142:
            app.btn_update.draw(app.screen, app.fonts["small_bold"], mouse_pos)

    app.btn_settings.label = t("btn_settings")
    app.btn_pin.label = t("btn_pin")
    app.btn_demo.label = t("btn_demo")
    app.btn_bureau.label = t("btn_bureau")
    app.btn_custom.label = t("btn_custom")
    app.btn_recenter.label = t("btn_recenter")
    app.btn_random.label = t("btn_random")

    app.btn_settings.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_pin.accent = th.toggle_teal
    app.btn_pin.active = app.settings.always_on_top
    app.btn_pin.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_demo.accent = th.toggle_pink
    app.btn_demo.active = app.audio.demo_mode
    app.btn_demo.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_obs.accent = th.toggle_green
    app.btn_obs.active = app.obs_mode
    app.btn_obs.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_bureau.draw(app.screen, app.fonts["bold"], mouse_pos)


def _draw_stage_pets(app: Any, stage: pygame.Rect, audio: AudioFrame, mouse_pos: Tuple[int, int]) -> None:
    th = get_theme()
    app.pet_rects = []
    app.badge_rects = []
    app.resize_handle_rect = None
    num_pets = len(app.settings.pets)

    for i, cfg in enumerate(app.settings.pets):
        sig = audio.pet_signals[i] if i < len(audio.pet_signals) else PetAudioSignal()
        ax, ay = app._pet_stage_anchor(i)
        is_sel = i == app.selected_pet_idx

        if cfg.visible:
            r = app.animators[i].draw(
                app.screen,
                anchor_x=ax,
                ground_y=ay,
                cfg=cfg,
                sig=sig,
                show_effects=app.settings.show_visualizer,
                transparent_mode=False,
                selected=is_sel,
            )
            app.pet_rects.append(r)

            if is_sel and (r.inflate(24, 24).collidepoint(mouse_pos) or app._resizing_pet_idx == i):
                hr = pygame.Rect(r.right - 8, r.top - 8, 16, 16)
                pygame.draw.rect(app.screen, th.panel_bg, hr, border_radius=4)
                pygame.draw.rect(app.screen, th.accent_cyan, hr, width=2, border_radius=4)
                pygame.draw.line(
                    app.screen, th.accent_cyan, (hr.left + 4, hr.bottom - 4), (hr.right - 4, hr.top + 4), 2
                )
                app.resize_handle_rect = hr
        else:
            ph = pygame.Rect(ax - 46, ay - 96, 92, 92)
            app.pet_rects.append(ph)
            ph_s = pygame.Surface(ph.size, pygame.SRCALPHA)
            pygame.draw.rect(ph_s, (*cfg.color, 20 if is_sel else 10), ph_s.get_rect(), border_radius=14)
            pygame.draw.rect(ph_s, (*cfg.color, 90 if is_sel else 45), ph_s.get_rect(), width=1, border_radius=14)
            app.screen.blit(ph_s, ph.topleft)
            mt = app.fonts["small"].render(t("masked_label"), True, th.text_muted)
            app.screen.blit(mt, mt.get_rect(center=ph.center))

        badge_y = min(stage.bottom - 26, ay + 12)
        app.badge_rects.append(
            draw_pet_badge(
                app.screen,
                cfg,
                ax,
                badge_y,
                sig,
                is_sel,
                num_pets=num_pets,
                audio_mode=app.settings.audio_mode,
                font_small_bold=app.fonts["small_bold"],
                pet_idx=i,
            )
        )


def _draw_stage_dock(app: Any, w: int, h: int, mouse_pos: Tuple[int, int]) -> None:
    th = get_theme()
    dock_top = h - 224
    dock = pygame.Rect(20, dock_top, w - 40, 210)
    draw_themed_rect(app.screen, dock, th.panel_bg, th.panel_border, border_radius=16)

    # Row 1: Source Audio + Refresh
    sel_cfg = app.settings.pets[app.selected_pet_idx]
    if app.settings.audio_mode == "per_pet":
        pet_src = sel_cfg.source_label or (
            t("source_global_dev", dev=app.audio.current_device.display_name)
            if app.audio.current_device
            else t("source_global_audio_pc")
        )
        src_label = t("source_pet_fmt", n=app.selected_pet_idx + 1, src=pet_src)
    elif app.audio.demo_mode:
        src_label = t("source_global_demo")
    elif app.audio.current_device:
        src_label = t("source_global_fmt", dev=app.audio.current_device.display_name)
    else:
        src_label = t("source_global_none")
    app.btn_source.label = src_label
    app.btn_source.draw(app.screen, app.fonts["ui"], mouse_pos)
    cx_ch, cy_ch = app.btn_source.rect.right - 16, app.btn_source.rect.centery
    pygame.draw.polygon(app.screen, th.text_muted, [(cx_ch - 5, cy_ch - 2), (cx_ch + 5, cy_ch - 2), (cx_ch, cy_ch + 4)])

    app.btn_refresh.draw(app.screen, app.fonts["bold"], mouse_pos)
    rcx, rcy = app.btn_refresh.rect.center
    pygame.draw.arc(
        app.screen, th.text_main, pygame.Rect(rcx - 7, rcy - 7, 14, 14), math.radians(35), math.radians(325), 2
    )
    pygame.draw.polygon(app.screen, th.text_main, [(rcx + 4, rcy - 7), (rcx + 8, rcy - 3), (rcx + 2, rcy - 2)])

    # Row 2: Pet selector tabs
    for i, btn in enumerate(app.pet_tab_buttons):
        cfg = app.settings.pets[i]
        p_col = get_pet_ui_color(i, cfg.color)
        char = app.animators[i].character
        cname = char.name if (cfg.visible and char is not None) else t("masked_label")
        btn.label = f"{cfg.name}: {cname}" if len(app.settings.pets) <= 3 else f"P{i + 1}: {cname}"
        if th.retro_bevel:
            btn.accent = p_col
        elif th.pet_palette:
            btn.accent = th.btn_active
        else:
            btn.accent = lerp_color(th.btn_bg, p_col, 0.36 if not th.is_light else 0.50)
        btn.active = i == app.selected_pet_idx
        btn.draw(app.screen, app.fonts["small_bold"] if btn.active else app.fonts["small"], mouse_pos)
        dot_col = th.text_on_accent if (th.retro_bevel and btn.active) else p_col
        pygame.draw.circle(app.screen, dot_col, (btn.rect.left + 10, btn.rect.centery), 4)

    # Row 3: Mascot controls
    app.btn_prev_mascot.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_gallery.label = t("btn_gallery_fmt", count=len(app.builtin_characters), n=app.selected_pet_idx + 1)
    app.btn_gallery.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_next_mascot.draw(app.screen, app.fonts["bold"], mouse_pos)
    app.btn_custom.active = bool(sel_cfg.custom_sprite_path)
    app.btn_custom.draw(app.screen, app.fonts["ui"], mouse_pos)
    app.btn_hide.label = t("btn_hide") if sel_cfg.visible else t("btn_show")
    app.btn_hide.active = not sel_cfg.visible
    app.btn_hide.draw(app.screen, app.fonts["ui"], mouse_pos)

    # Row 4: Click-Through + Recenter + Info + Random
    app.btn_click_through.accent = th.toggle_pink
    app.btn_click_through.label = f"{t('btn_click_through')} : {t('on') if app.settings.click_through else t('off')}"
    app.btn_click_through.active = app.settings.click_through
    app.btn_click_through.draw(app.screen, app.fonts["small_bold"], mouse_pos)
    app.btn_recenter.draw(app.screen, app.fonts["small_bold"], mouse_pos)

    info_x = app.btn_recenter.rect.right + 14
    info_max_w = max(60, app.btn_random.rect.left - 14 - info_x)
    info_s = t(
        "stage_info_fmt",
        n=app.selected_pet_idx + 1,
        fmin=int(sel_cfg.freq_min),
        fmax=int(sel_cfg.freq_max),
        size=sel_cfg.image_size,
        opacity=int(sel_cfg.opacity),
        fps=app.settings.frame_rate,
    )
    info_surf = app.fonts["small"].render(truncate_text(app.fonts["small"], info_s, info_max_w), True, th.text_muted)
    app.screen.blit(info_surf, (info_x, app.btn_click_through.rect.top + 8))

    app.btn_random.draw(app.screen, app.fonts["small_bold"], mouse_pos)

    tip = app.fonts["small"].render(t("stage_tip"), True, th.text_subtle)
    app.screen.blit(tip, tip.get_rect(center=(w // 2, dock.bottom - 14)))


def draw_stage(app: Any, audio: AudioFrame) -> None:
    """Render the full Stage view: animated backdrop, header, pets, control dock, toast, and modals."""
    if app.screen.get_size() != app.stage_size:
        app._sync_stage_size()
    th = get_theme()
    w, h = app.stage_size
    mouse_pos = pygame.mouse.get_pos()
    stage = app._stage_area_rect()
    floor_y = int(stage.top + 0.84 * stage.height)

    max_flash = max((a.beat_flash for a in app.animators), default=0.0)
    app.bg.draw(app.screen, audio, max_flash, floor_y, app.settings.show_visualizer)

    _draw_stage_header(app, audio, max_flash, mouse_pos)
    _draw_stage_pets(app, stage, audio, mouse_pos)
    _draw_stage_dock(app, w, h, mouse_pos)

    if app.toast_timer > 0.0 and app.toast_text:
        alpha = min(235, int(235 * min(1.0, app.toast_timer * 2.0)))
        msg = truncate_text(app.fonts["small"], app.toast_text, w - 120)
        tw, th_px = app.fonts["small"].size(msg)
        toast_surf = pygame.Surface((tw + 26, th_px + 10), pygame.SRCALPHA)
        pygame.draw.rect(toast_surf, (*th.toast_bg, alpha), toast_surf.get_rect(), border_radius=12)
        pygame.draw.rect(toast_surf, (*th.accent_cyan, alpha), toast_surf.get_rect(), width=1, border_radius=12)
        txt = app.fonts["small"].render(msg, True, th.text_main)
        toast_surf.blit(txt, (13, 5))
        app.screen.blit(toast_surf, toast_surf.get_rect(midtop=(w // 2, 56)))

    app._draw_dropdown_if_open(mouse_pos)
    app._draw_gallery_if_open(mouse_pos)
    app.whats_new.draw(app.screen, app.fonts, mouse_pos)
