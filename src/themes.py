"""Graphical themes for MusicPet UI (Stage, Settings, Modals) and Desktop Mode visual effects."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


@dataclass(frozen=True)
class Theme:
    """Complete color palette and visual style for both window UI and Desktop Mode effects."""

    key: str
    name_key: str
    short_name_key: str
    is_light: bool
    swatch_bg: RGB
    swatch_accent: RGB

    # Window / gradient background
    bg_top: RGB
    bg_bottom: RGB

    # Surfaces & panels
    panel_bg: RGB
    panel_alt_bg: RGB
    panel_inner_bg: RGB
    panel_border: RGB
    divider: RGB

    # Controls & buttons
    btn_bg: RGB
    btn_hover: RGB
    btn_hover_border: RGB
    btn_active: RGB
    btn_active_border: RGB
    input_bg: RGB
    input_focus_bg: RGB
    track_bg: RGB
    row_hover_bg: RGB
    chip_bg: RGB
    badge_bg: RGB
    badge_selected_bg: RGB

    # Typography
    text_main: RGB
    text_muted: RGB
    text_subtle: RGB
    text_on_accent: RGB
    text_on_selection: RGB

    # Semantic accents
    accent_cyan: RGB
    accent_pink: RGB
    accent_gold: RGB
    accent_mint: RGB
    accent_purple: RGB
    accent_danger: RGB
    accent_close_hover_bg: RGB
    accent_close_hover_border: RGB
    accent_close_hover_fg: RGB

    # Modal backdrop & toast
    modal_dim: RGBA
    toast_bg: RGB

    # Stage & EQ accents
    stage_glow_base: RGB
    stage_floor_base: RGB
    stage_backdrop_style: str  # "midnight" | "cyberpunk" | "sakura" | "synthwave" | "matcha" | "nord"
    eq_bg: RGB
    eq_plot_bg: RGB
    eq_grid: RGB
    eq_tick: RGB
    eq_dim_bar_base: RGB
    preview_bg: RGB
    preview_pill_bg: RGB

    # Desktop Mode (Mode Bureau) themed visual style & particle palette
    bureau_style: (
        str  # "midnight" | "cyberpunk" | "sakura" | "synthwave" | "matcha" | "nord" | "minimal_dark" | "win95"
    )
    bureau_aura_color: RGB
    bureau_floor_color: RGB
    bureau_accent_color: RGB
    bureau_shadow_color: RGB
    particle_palette: Tuple[RGB, RGB, RGB, RGB]
    confetti_palette: Tuple[RGB, RGB, RGB, RGB, RGB]
    zzz_color: RGB
    signature_particle: str  # "" | "petal" | "snowflake" | "leaf" | "spark"
    retro_bevel: bool = False
    toggle_pink: RGB = (196, 62, 148)
    toggle_teal: RGB = (44, 128, 152)
    toggle_green: RGB = (34, 156, 84)
    toggle_purple: RGB = (112, 82, 220)
    toggle_blue: RGB = (52, 142, 190)
    toggle_support: RGB = (255, 94, 91)
    pet_palette: Tuple[RGB, ...] = ()


DEFAULT_THEME_KEY = "midnight"

THEMES: Dict[str, Theme] = {
    "midnight": Theme(
        key="midnight",
        name_key="theme_midnight",
        short_name_key="theme_short_midnight",
        is_light=False,
        swatch_bg=(24, 25, 44),
        swatch_accent=(92, 74, 212),
        bg_top=(15, 16, 30),
        bg_bottom=(26, 22, 46),
        panel_bg=(24, 25, 44),
        panel_alt_bg=(24, 26, 48),
        panel_inner_bg=(14, 16, 32),
        panel_border=(56, 58, 92),
        divider=(42, 46, 76),
        btn_bg=(36, 38, 66),
        btn_hover=(50, 54, 92),
        btn_hover_border=(96, 102, 156),
        btn_active=(92, 74, 212),
        btn_active_border=(138, 122, 255),
        input_bg=(32, 34, 58),
        input_focus_bg=(18, 20, 38),
        track_bg=(42, 44, 72),
        row_hover_bg=(30, 32, 56),
        chip_bg=(40, 43, 74),
        badge_bg=(24, 24, 44),
        badge_selected_bg=(34, 32, 58),
        text_main=(242, 244, 255),
        text_muted=(156, 162, 198),
        text_subtle=(122, 128, 164),
        text_on_accent=(248, 250, 255),
        text_on_selection=(16, 18, 34),
        accent_cyan=(76, 238, 250),
        accent_pink=(255, 98, 190),
        accent_gold=(255, 216, 92),
        accent_mint=(104, 248, 174),
        accent_purple=(176, 138, 255),
        accent_danger=(186, 46, 78),
        accent_close_hover_bg=(96, 42, 62),
        accent_close_hover_border=(255, 128, 152),
        accent_close_hover_fg=(255, 205, 216),
        modal_dim=(6, 6, 14, 190),
        toast_bg=(18, 20, 40),
        stage_glow_base=(92, 74, 224),
        stage_floor_base=(56, 58, 96),
        stage_backdrop_style="midnight",
        eq_bg=(14, 16, 32),
        eq_plot_bg=(18, 20, 38),
        eq_grid=(32, 35, 62),
        eq_tick=(112, 118, 152),
        eq_dim_bar_base=(30, 32, 56),
        preview_bg=(14, 16, 32),
        preview_pill_bg=(28, 31, 60),
        bureau_style="midnight",
        bureau_aura_color=(112, 92, 245),
        bureau_floor_color=(76, 238, 250),
        bureau_accent_color=(255, 98, 190),
        bureau_shadow_color=(10, 10, 24),
        particle_palette=((255, 98, 190), (76, 238, 250), (255, 216, 92), (104, 248, 174)),
        confetti_palette=((255, 98, 190), (255, 216, 92), (104, 248, 174), (76, 238, 250), (176, 138, 255)),
        zzz_color=(176, 198, 255),
        signature_particle="",
    ),
    "cyberpunk": Theme(
        key="cyberpunk",
        name_key="theme_cyberpunk",
        short_name_key="theme_short_cyberpunk",
        is_light=False,
        swatch_bg=(10, 12, 24),
        swatch_accent=(0, 240, 255),
        bg_top=(7, 9, 18),
        bg_bottom=(20, 8, 36),
        panel_bg=(13, 16, 30),
        panel_alt_bg=(16, 18, 36),
        panel_inner_bg=(8, 10, 20),
        panel_border=(34, 96, 124),
        divider=(28, 66, 92),
        btn_bg=(20, 26, 48),
        btn_hover=(30, 42, 74),
        btn_hover_border=(0, 240, 255),
        btn_active=(214, 26, 124),
        btn_active_border=(255, 94, 182),
        input_bg=(16, 22, 42),
        input_focus_bg=(8, 12, 26),
        track_bg=(24, 34, 58),
        row_hover_bg=(20, 28, 52),
        chip_bg=(24, 38, 64),
        badge_bg=(12, 16, 30),
        badge_selected_bg=(26, 18, 48),
        text_main=(236, 252, 255),
        text_muted=(124, 186, 208),
        text_subtle=(86, 134, 158),
        text_on_accent=(250, 254, 255),
        text_on_selection=(8, 10, 20),
        accent_cyan=(0, 240, 255),
        accent_pink=(255, 42, 157),
        accent_gold=(255, 230, 0),
        accent_mint=(57, 255, 156),
        accent_purple=(188, 92, 255),
        accent_danger=(226, 38, 86),
        accent_close_hover_bg=(116, 20, 62),
        accent_close_hover_border=(255, 42, 157),
        accent_close_hover_fg=(255, 210, 232),
        modal_dim=(3, 4, 10, 205),
        toast_bg=(12, 16, 32),
        stage_glow_base=(0, 198, 224),
        stage_floor_base=(0, 168, 196),
        stage_backdrop_style="cyberpunk",
        eq_bg=(8, 10, 20),
        eq_plot_bg=(10, 14, 28),
        eq_grid=(22, 54, 76),
        eq_tick=(86, 166, 192),
        eq_dim_bar_base=(18, 28, 48),
        preview_bg=(8, 10, 20),
        preview_pill_bg=(20, 26, 52),
        bureau_style="cyberpunk",
        bureau_aura_color=(0, 236, 255),
        bureau_floor_color=(0, 240, 255),
        bureau_accent_color=(255, 42, 157),
        bureau_shadow_color=(4, 6, 16),
        particle_palette=((0, 240, 255), (255, 42, 157), (255, 230, 0), (57, 255, 156)),
        confetti_palette=((0, 240, 255), (255, 42, 157), (255, 230, 0), (57, 255, 156), (188, 92, 255)),
        zzz_color=(120, 236, 255),
        signature_particle="spark",
    ),
    "sakura": Theme(
        key="sakura",
        name_key="theme_sakura",
        short_name_key="theme_short_sakura",
        is_light=True,
        swatch_bg=(255, 236, 243),
        swatch_accent=(232, 91, 143),
        bg_top=(255, 244, 248),
        bg_bottom=(251, 225, 236),
        panel_bg=(255, 250, 252),
        panel_alt_bg=(255, 246, 250),
        panel_inner_bg=(250, 235, 241),
        panel_border=(226, 178, 196),
        divider=(235, 198, 212),
        btn_bg=(247, 227, 235),
        btn_hover=(242, 212, 224),
        btn_hover_border=(224, 114, 154),
        btn_active=(224, 86, 138),
        btn_active_border=(192, 54, 108),
        input_bg=(255, 244, 248),
        input_focus_bg=(255, 255, 255),
        track_bg=(235, 206, 218),
        row_hover_bg=(250, 234, 241),
        chip_bg=(246, 222, 232),
        badge_bg=(255, 247, 250),
        badge_selected_bg=(252, 226, 237),
        text_main=(62, 32, 48),
        text_muted=(136, 92, 114),
        text_subtle=(158, 116, 138),
        text_on_accent=(255, 252, 254),
        text_on_selection=(255, 252, 254),
        accent_cyan=(46, 146, 186),
        accent_pink=(226, 78, 136),
        accent_gold=(216, 136, 46),
        accent_mint=(54, 162, 122),
        accent_purple=(158, 98, 204),
        accent_danger=(204, 62, 92),
        accent_close_hover_bg=(242, 190, 204),
        accent_close_hover_border=(214, 72, 108),
        accent_close_hover_fg=(148, 28, 60),
        modal_dim=(48, 22, 36, 135),
        toast_bg=(255, 248, 251),
        stage_glow_base=(244, 150, 188),
        stage_floor_base=(218, 156, 180),
        stage_backdrop_style="sakura",
        eq_bg=(252, 238, 244),
        eq_plot_bg=(246, 226, 235),
        eq_grid=(226, 192, 206),
        eq_tick=(136, 94, 116),
        eq_dim_bar_base=(230, 204, 216),
        preview_bg=(252, 238, 244),
        preview_pill_bg=(246, 222, 233),
        bureau_style="sakura",
        bureau_aura_color=(255, 162, 198),
        bureau_floor_color=(244, 132, 174),
        bureau_accent_color=(255, 204, 224),
        bureau_shadow_color=(112, 58, 84),
        particle_palette=((255, 138, 184), (255, 186, 212), (245, 166, 118), (112, 206, 168)),
        confetti_palette=((255, 138, 184), (255, 196, 218), (250, 182, 126), (132, 214, 180), (194, 154, 238)),
        zzz_color=(214, 126, 168),
        signature_particle="petal",
    ),
    "synthwave": Theme(
        key="synthwave",
        name_key="theme_synthwave",
        short_name_key="theme_short_synthwave",
        is_light=False,
        swatch_bg=(38, 14, 58),
        swatch_accent=(255, 118, 92),
        bg_top=(23, 10, 44),
        bg_bottom=(62, 16, 60),
        panel_bg=(34, 16, 56),
        panel_alt_bg=(40, 18, 64),
        panel_inner_bg=(22, 10, 38),
        panel_border=(112, 50, 132),
        divider=(84, 38, 104),
        btn_bg=(52, 24, 82),
        btn_hover=(74, 34, 112),
        btn_hover_border=(255, 144, 82),
        btn_active=(230, 74, 132),
        btn_active_border=(255, 166, 98),
        input_bg=(42, 20, 68),
        input_focus_bg=(26, 12, 46),
        track_bg=(60, 28, 92),
        row_hover_bg=(44, 20, 72),
        chip_bg=(58, 28, 88),
        badge_bg=(34, 16, 56),
        badge_selected_bg=(56, 22, 76),
        text_main=(255, 240, 248),
        text_muted=(212, 162, 204),
        text_subtle=(166, 116, 168),
        text_on_accent=(255, 248, 252),
        text_on_selection=(26, 10, 42),
        accent_cyan=(68, 229, 255),
        accent_pink=(255, 84, 168),
        accent_gold=(255, 178, 72),
        accent_mint=(124, 246, 198),
        accent_purple=(214, 106, 255),
        accent_danger=(226, 54, 96),
        accent_close_hover_bg=(132, 34, 72),
        accent_close_hover_border=(255, 118, 152),
        accent_close_hover_fg=(255, 222, 230),
        modal_dim=(14, 4, 24, 195),
        toast_bg=(32, 14, 52),
        stage_glow_base=(255, 92, 128),
        stage_floor_base=(186, 62, 148),
        stage_backdrop_style="synthwave",
        eq_bg=(22, 10, 38),
        eq_plot_bg=(28, 12, 48),
        eq_grid=(64, 30, 88),
        eq_tick=(176, 122, 176),
        eq_dim_bar_base=(48, 22, 72),
        preview_bg=(22, 10, 38),
        preview_pill_bg=(48, 22, 74),
        bureau_style="synthwave",
        bureau_aura_color=(255, 108, 124),
        bureau_floor_color=(255, 158, 66),
        bureau_accent_color=(245, 66, 203),
        bureau_shadow_color=(24, 6, 36),
        particle_palette=((255, 94, 142), (255, 178, 72), (245, 66, 203), (68, 229, 255)),
        confetti_palette=((255, 94, 142), (255, 178, 72), (245, 66, 203), (68, 229, 255), (255, 226, 118)),
        zzz_color=(232, 172, 255),
        signature_particle="",
    ),
    "matcha": Theme(
        key="matcha",
        name_key="theme_matcha",
        short_name_key="theme_short_matcha",
        is_light=False,
        swatch_bg=(22, 36, 28),
        swatch_accent=(130, 217, 138),
        bg_top=(15, 24, 19),
        bg_bottom=(27, 42, 33),
        panel_bg=(23, 36, 29),
        panel_alt_bg=(26, 40, 32),
        panel_inner_bg=(15, 24, 19),
        panel_border=(62, 94, 74),
        divider=(46, 72, 56),
        btn_bg=(34, 52, 42),
        btn_hover=(48, 74, 58),
        btn_hover_border=(130, 217, 138),
        btn_active=(64, 146, 94),
        btn_active_border=(138, 226, 156),
        input_bg=(29, 45, 36),
        input_focus_bg=(17, 28, 22),
        track_bg=(40, 62, 49),
        row_hover_bg=(28, 44, 35),
        chip_bg=(38, 58, 46),
        badge_bg=(22, 34, 27),
        badge_selected_bg=(34, 54, 42),
        text_main=(238, 247, 238),
        text_muted=(162, 194, 170),
        text_subtle=(122, 154, 132),
        text_on_accent=(246, 254, 248),
        text_on_selection=(14, 24, 18),
        accent_cyan=(108, 220, 206),
        accent_pink=(242, 138, 158),
        accent_gold=(242, 204, 108),
        accent_mint=(130, 226, 138),
        accent_purple=(176, 156, 226),
        accent_danger=(196, 74, 88),
        accent_close_hover_bg=(104, 46, 54),
        accent_close_hover_border=(242, 138, 158),
        accent_close_hover_fg=(255, 218, 224),
        modal_dim=(6, 12, 8, 190),
        toast_bg=(18, 30, 23),
        stage_glow_base=(92, 178, 118),
        stage_floor_base=(76, 122, 92),
        stage_backdrop_style="matcha",
        eq_bg=(15, 24, 19),
        eq_plot_bg=(19, 31, 24),
        eq_grid=(40, 64, 49),
        eq_tick=(126, 162, 136),
        eq_dim_bar_base=(32, 50, 39),
        preview_bg=(15, 24, 19),
        preview_pill_bg=(30, 48, 37),
        bureau_style="matcha",
        bureau_aura_color=(122, 214, 134),
        bureau_floor_color=(158, 226, 146),
        bureau_accent_color=(242, 204, 108),
        bureau_shadow_color=(10, 20, 14),
        particle_palette=((130, 226, 138), (242, 204, 108), (108, 220, 206), (242, 138, 158)),
        confetti_palette=((130, 226, 138), (242, 204, 108), (108, 220, 206), (242, 138, 158), (192, 236, 154)),
        zzz_color=(182, 226, 196),
        signature_particle="leaf",
    ),
    "nord": Theme(
        key="nord",
        name_key="theme_nord",
        short_name_key="theme_short_nord",
        is_light=True,
        swatch_bg=(236, 242, 249),
        swatch_accent=(59, 130, 196),
        bg_top=(238, 244, 250),
        bg_bottom=(216, 228, 242),
        panel_bg=(248, 251, 254),
        panel_alt_bg=(243, 248, 253),
        panel_inner_bg=(230, 238, 247),
        panel_border=(184, 202, 222),
        divider=(202, 216, 232),
        btn_bg=(227, 236, 246),
        btn_hover=(210, 224, 240),
        btn_hover_border=(74, 138, 198),
        btn_active=(56, 122, 188),
        btn_active_border=(36, 92, 152),
        input_bg=(242, 247, 252),
        input_focus_bg=(255, 255, 255),
        track_bg=(206, 218, 234),
        row_hover_bg=(232, 240, 249),
        chip_bg=(220, 232, 245),
        badge_bg=(246, 250, 254),
        badge_selected_bg=(224, 236, 249),
        text_main=(32, 44, 62),
        text_muted=(90, 108, 132),
        text_subtle=(116, 134, 158),
        text_on_accent=(250, 253, 255),
        text_on_selection=(250, 253, 255),
        accent_cyan=(36, 142, 168),
        accent_pink=(206, 76, 124),
        accent_gold=(204, 140, 38),
        accent_mint=(46, 158, 122),
        accent_purple=(124, 102, 196),
        accent_danger=(196, 62, 78),
        accent_close_hover_bg=(240, 202, 210),
        accent_close_hover_border=(196, 62, 78),
        accent_close_hover_fg=(142, 32, 48),
        modal_dim=(24, 34, 52, 135),
        toast_bg=(248, 251, 255),
        stage_glow_base=(116, 178, 228),
        stage_floor_base=(146, 174, 206),
        stage_backdrop_style="nord",
        eq_bg=(232, 240, 248),
        eq_plot_bg=(222, 233, 244),
        eq_grid=(190, 206, 224),
        eq_tick=(96, 114, 138),
        eq_dim_bar_base=(200, 214, 230),
        preview_bg=(232, 240, 248),
        preview_pill_bg=(218, 230, 244),
        bureau_style="nord",
        bureau_aura_color=(122, 198, 236),
        bureau_floor_color=(98, 178, 224),
        bureau_accent_color=(172, 232, 248),
        bureau_shadow_color=(46, 68, 96),
        particle_palette=((76, 168, 224), (118, 214, 232), (82, 196, 162), (222, 118, 156)),
        confetti_palette=((76, 168, 224), (118, 214, 232), (82, 196, 162), (232, 176, 86), (156, 138, 222)),
        zzz_color=(102, 156, 212),
        signature_particle="snowflake",
    ),
    "minimal_dark": Theme(
        key="minimal_dark",
        name_key="theme_minimal_dark",
        short_name_key="theme_short_minimal_dark",
        is_light=False,
        swatch_bg=(16, 16, 20),
        swatch_accent=(224, 224, 232),
        bg_top=(11, 11, 13),
        bg_bottom=(18, 18, 22),
        panel_bg=(20, 20, 24),
        panel_alt_bg=(22, 22, 27),
        panel_inner_bg=(14, 14, 17),
        panel_border=(44, 44, 52),
        divider=(36, 36, 44),
        btn_bg=(28, 28, 34),
        btn_hover=(40, 40, 48),
        btn_hover_border=(110, 110, 124),
        btn_active=(74, 74, 86),
        btn_active_border=(186, 186, 200),
        input_bg=(25, 25, 30),
        input_focus_bg=(15, 15, 18),
        track_bg=(34, 34, 42),
        row_hover_bg=(26, 26, 32),
        chip_bg=(32, 32, 38),
        badge_bg=(18, 18, 22),
        badge_selected_bg=(30, 30, 36),
        text_main=(236, 236, 242),
        text_muted=(144, 144, 156),
        text_subtle=(98, 98, 110),
        text_on_accent=(248, 248, 252),
        text_on_selection=(12, 12, 16),
        accent_cyan=(214, 214, 224),
        accent_pink=(182, 182, 194),
        accent_gold=(156, 156, 168),
        accent_mint=(232, 232, 240),
        accent_purple=(168, 168, 182),
        accent_danger=(166, 62, 72),
        accent_close_hover_bg=(76, 36, 42),
        accent_close_hover_border=(196, 98, 108),
        accent_close_hover_fg=(246, 214, 218),
        modal_dim=(4, 4, 6, 198),
        toast_bg=(18, 18, 22),
        stage_glow_base=(96, 96, 110),
        stage_floor_base=(54, 54, 64),
        stage_backdrop_style="minimal_dark",
        eq_bg=(14, 14, 17),
        eq_plot_bg=(17, 17, 21),
        eq_grid=(32, 32, 39),
        eq_tick=(110, 110, 122),
        eq_dim_bar_base=(28, 28, 34),
        preview_bg=(14, 14, 17),
        preview_pill_bg=(26, 26, 32),
        bureau_style="minimal_dark",
        bureau_aura_color=(168, 168, 182),
        bureau_floor_color=(220, 220, 230),
        bureau_accent_color=(128, 128, 140),
        bureau_shadow_color=(6, 6, 8),
        particle_palette=((236, 236, 242), (188, 188, 200), (144, 144, 158), (212, 212, 222)),
        confetti_palette=((236, 236, 242), (196, 196, 208), (156, 156, 168), (120, 120, 134), (248, 248, 252)),
        zzz_color=(168, 168, 180),
        signature_particle="",
        toggle_pink=(78, 78, 90),
        toggle_teal=(68, 68, 80),
        toggle_green=(74, 74, 86),
        toggle_purple=(82, 82, 96),
        toggle_blue=(72, 72, 84),
        toggle_support=(92, 64, 70),
        pet_palette=(
            (224, 224, 232),
            (194, 194, 206),
            (164, 164, 178),
            (210, 210, 220),
            (178, 178, 192),
            (148, 148, 162),
        ),
    ),
    "win95": Theme(
        key="win95",
        name_key="theme_win95",
        short_name_key="theme_short_win95",
        is_light=True,
        swatch_bg=(0, 128, 128),
        swatch_accent=(192, 192, 192),
        bg_top=(0, 128, 128),
        bg_bottom=(0, 112, 112),
        panel_bg=(192, 192, 192),
        panel_alt_bg=(192, 192, 192),
        panel_inner_bg=(176, 176, 176),
        panel_border=(128, 128, 128),
        divider=(128, 128, 128),
        btn_bg=(192, 192, 192),
        btn_hover=(210, 210, 210),
        btn_hover_border=(0, 0, 128),
        btn_active=(0, 0, 128),
        btn_active_border=(0, 0, 96),
        input_bg=(255, 255, 255),
        input_focus_bg=(255, 255, 255),
        track_bg=(160, 160, 160),
        row_hover_bg=(180, 180, 180),
        chip_bg=(212, 212, 212),
        badge_bg=(192, 192, 192),
        badge_selected_bg=(216, 216, 224),
        text_main=(0, 0, 0),
        text_muted=(64, 64, 64),
        text_subtle=(88, 88, 88),
        text_on_accent=(255, 255, 255),
        text_on_selection=(255, 255, 255),
        accent_cyan=(0, 0, 128),
        accent_pink=(128, 0, 128),
        accent_gold=(128, 128, 0),
        accent_mint=(0, 128, 64),
        accent_purple=(128, 0, 128),
        accent_danger=(180, 0, 0),
        accent_close_hover_bg=(168, 32, 32),
        accent_close_hover_border=(96, 0, 0),
        accent_close_hover_fg=(255, 255, 255),
        modal_dim=(0, 32, 32, 140),
        toast_bg=(255, 255, 225),
        stage_glow_base=(0, 168, 168),
        stage_floor_base=(192, 192, 192),
        stage_backdrop_style="win95",
        eq_bg=(192, 192, 192),
        eq_plot_bg=(0, 0, 0),
        eq_grid=(0, 72, 72),
        eq_tick=(0, 0, 0),
        eq_dim_bar_base=(0, 56, 56),
        preview_bg=(0, 128, 128),
        preview_pill_bg=(192, 192, 192),
        bureau_style="win95",
        bureau_aura_color=(0, 160, 160),
        bureau_floor_color=(192, 192, 192),
        bureau_accent_color=(0, 0, 128),
        bureau_shadow_color=(32, 32, 32),
        particle_palette=((0, 200, 200), (255, 255, 0), (0, 255, 0), (255, 0, 255)),
        confetti_palette=((0, 128, 128), (0, 0, 128), (255, 255, 0), (0, 192, 0), (192, 0, 192)),
        zzz_color=(0, 0, 128),
        signature_particle="spark",
        retro_bevel=True,
        toggle_pink=(128, 0, 128),
        toggle_teal=(0, 128, 128),
        toggle_green=(0, 128, 0),
        toggle_purple=(0, 0, 128),
        toggle_blue=(0, 96, 144),
        toggle_support=(164, 38, 38),
        pet_palette=(
            (0, 0, 128),
            (0, 128, 128),
            (0, 128, 0),
            (128, 0, 128),
            (128, 128, 0),
            (128, 0, 0),
        ),
    ),
}

THEME_ORDER: Tuple[str, ...] = (
    "midnight",
    "cyberpunk",
    "sakura",
    "synthwave",
    "matcha",
    "nord",
    "minimal_dark",
    "win95",
)

_active_theme: Theme = THEMES[DEFAULT_THEME_KEY]


def is_valid_theme(key: str) -> bool:
    return key in THEMES


def get_theme_by_key(key: str) -> Theme:
    return THEMES.get(key, THEMES[DEFAULT_THEME_KEY])


def get_theme() -> Theme:
    return _active_theme


def set_theme(key: str) -> Theme:
    global _active_theme
    _active_theme = get_theme_by_key(key)
    return _active_theme


def next_theme_key(current_key: str) -> str:
    if current_key not in THEME_ORDER:
        return THEME_ORDER[0]
    idx = THEME_ORDER.index(current_key)
    return THEME_ORDER[(idx + 1) % len(THEME_ORDER)]


def get_pet_ui_color(pet_idx: int, raw_color: RGB) -> RGB:
    """Resolve pet accent color for UI widgets (honoring monochrome/retro theme overrides)."""
    th = _active_theme
    if th.pet_palette:
        return th.pet_palette[pet_idx % len(th.pet_palette)]
    return raw_color
