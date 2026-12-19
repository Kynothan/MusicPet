"""Configurable 2D sprite animation physics driven by per-pet PetConfig & PetAudioSignal."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

import pygame

from .audio_engine import PetAudioSignal
from .settings import PetConfig
from .sprite_loader import SpriteCharacter


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    kind: str  # "note1", "note2", "spark", "zzz"
    color: Tuple[int, int, int]
    size: float
    wobble_phase: float


@dataclass
class BeatRing:
    radius: float
    max_radius: float
    life: float
    max_life: float
    color: Tuple[int, int, int]


def _mix(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


class PetAnimator:
    """Drives 2D sprite transforms, spring physics, resize, opacity, and particles from PetConfig."""

    def __init__(self, character: Optional[SpriteCharacter]) -> None:
        self.character: Optional[SpriteCharacter] = character
        self.time: float = random.uniform(0.0, 2.0)
        self.silence_timer: float = 0.0
        self.state: str = "idle"

        # Dance & lip-sync state
        self.groove_side: int = random.choice((-1, 1))
        self.groove_timer: float = 0.0
        self.talk_timer: float = 0.0
        self.hype_timer: float = 0.0
        self.blink_timer: float = random.uniform(1.8, 4.5)
        self.blink_duration: float = 0.0
        self.zzz_timer: float = random.uniform(0.4, 1.2)

        # Custom animated sprite playback
        self.custom_frame_idx: int = 0
        self.custom_frame_timer: float = 0.0
        self.custom_flip_x: bool = False

        # Spring physics
        self.y_offset: float = 0.0
        self.vy: float = 0.0
        self.x_offset: float = 0.0
        self.vx: float = 0.0
        self.angle: float = 0.0
        self.v_angle: float = 0.0
        self.squash: float = 0.0       # <0 = squashed vertically, >0 = stretched vertically
        self.v_squash: float = 0.0

        # Effects
        self.particles: List[Particle] = []
        self.rings: List[BeatRing] = []
        self.beat_flash: float = 0.0

    def _palette(self, base_col: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
        return [
            base_col,
            _mix(base_col, (255, 255, 255), 0.35),
            _mix(base_col, (120, 238, 255), 0.4),
        ]

    def set_character(self, character: Optional[SpriteCharacter]) -> None:
        self.character = character
        self.custom_frame_idx = 0
        self.custom_frame_timer = 0.0
        self.custom_flip_x = False
        if character is not None:
            self.silence_timer = 0.0
            self.vy = -175.0
            self.v_squash = 2.4

    def trigger_pet_poke(self, base_col: Tuple[int, int, int] = (92, 242, 255)) -> None:
        if self.character is None:
            return
        self.silence_timer = 0.0
        self.vy = -220.0
        self.v_squash = 2.8
        self.hype_timer = 0.24
        self.groove_side *= -1
        for _ in range(4):
            self._spawn_particle("spark", base_col)

    def _spawn_particle(self, kind: str, base_col: Tuple[int, int, int]) -> None:
        if len(self.particles) > 26:
            return
        if kind == "zzz":
            self.particles.append(
                Particle(
                    x=random.uniform(16.0, 28.0),
                    y=-46.0,
                    vx=random.uniform(8.0, 18.0),
                    vy=random.uniform(-30.0, -22.0),
                    life=1.7,
                    max_life=1.7,
                    kind="zzz",
                    color=(176, 198, 255),
                    size=random.uniform(0.85, 1.15),
                    wobble_phase=random.uniform(0, math.tau),
                )
            )
            return

        angle = random.uniform(-math.pi * 0.85, -math.pi * 0.15)
        speed = random.uniform(48.0, 102.0)
        self.particles.append(
            Particle(
                x=random.uniform(-34.0, 34.0),
                y=random.uniform(-62.0, -18.0),
                vx=math.cos(angle) * speed * 0.72,
                vy=math.sin(angle) * speed - 22.0,
                life=random.uniform(0.72, 1.25),
                max_life=1.25,
                kind=kind,
                color=random.choice(self._palette(base_col)),
                size=random.uniform(0.8, 1.15),
                wobble_phase=random.uniform(0, math.tau),
            )
        )

    def _spawn_beat_ring(self, strength: float, base_col: Tuple[int, int, int], size_px: int) -> None:
        if len(self.rings) > 5:
            return
        scale = max(0.5, min(2.2, size_px / 152.0))
        self.rings.append(
            BeatRing(
                radius=20.0 * scale,
                max_radius=(64.0 + strength * 42.0) * scale,
                life=0.42,
                max_life=0.42,
                color=random.choice(self._palette(base_col)),
            )
        )

    def update(
        self,
        dt: float,
        cfg: PetConfig,
        sig: PetAudioSignal,
        global_active: bool,
        bpm: float = 0.0,
    ) -> None:
        if self.character is None or not cfg.visible:
            return

        dt = max(1e-4, min(dt, 0.05))
        self.time += dt

        energy = sig.energy
        peak_hit = sig.peak_hit
        peak_strength = sig.peak_strength
        band_active = sig.active

        if band_active:
            self.silence_timer = 0.0
        elif not global_active:
            self.silence_timer += dt
        else:
            self.silence_timer = min(self.silence_timer + dt * 0.4, 2.2)

        squash_max = max(0.0, min(0.60, cfg.squash_amount / 100.0))
        horiz_link = max(0.0, min(1.50, cfg.horizontal_link / 100.0))
        size_scale = max(0.5, min(2.0, cfg.image_size / 152.0))

        # Peak / beat impulse
        if peak_hit:
            self.groove_side *= -1
            self.groove_timer = 0.0
            self.beat_flash = min(1.0, 0.58 + peak_strength * 0.42)

            hop_power = (150.0 + peak_strength * 185.0 + energy * 55.0) * (0.7 + 0.3 * size_scale)
            if self.y_offset > -28.0 or self.vy > 0.0:
                self.vy = -hop_power
                self.v_squash += (1.9 + peak_strength * 4.2) * (0.4 + squash_max * 1.4)

            self.vx += self.groove_side * (62.0 + peak_strength * 88.0) * (0.4 + 0.6 * horiz_link)
            self.v_angle += self.groove_side * (65.0 + peak_strength * 95.0)

            if not self.character.is_builtin and len(self.character.frames) == 1 and peak_strength > 0.45:
                self.custom_flip_x = not self.custom_flip_x

            if peak_strength > 0.42 or energy > 0.48:
                self.hype_timer = 0.16
                self._spawn_beat_ring(peak_strength, cfg.color, cfg.image_size)
                if cfg.freq_min >= 1800.0:
                    self._spawn_particle("spark", cfg.color)
                    if peak_strength > 0.65:
                        self._spawn_particle("note1", cfg.color)
                else:
                    self._spawn_particle(random.choice(("note1", "note2")), cfg.color)
                    if peak_strength > 0.75:
                        self._spawn_particle("spark", cfg.color)
        elif band_active and energy > 0.09:
            # Keep grooving rhythmically left/right even between distinct peaks (vocals, synth, melody)
            beat_step = max(0.22, min(0.48, 60.0 / bpm)) if bpm >= 45.0 else max(0.20, 0.40 - energy * 0.16)
            self.groove_timer += dt
            if self.groove_timer >= beat_step:
                self.groove_timer -= beat_step
                self.groove_side *= -1
                self.v_angle += self.groove_side * (24.0 + energy * 34.0)
                self.vx += self.groove_side * (18.0 + energy * 28.0) * (0.4 + 0.6 * horiz_link)
        else:
            self.groove_timer = 0.0

        # High-frequency sparkles for treble-tuned pets
        if cfg.freq_min >= 1800.0 and energy > 0.38 and random.random() < dt * energy * 8.0:
            self._spawn_particle("spark", cfg.color)

        # True harmonic spring parameters from user settings
        omega = math.tau * max(1.0, min(12.0, cfg.spring_freq))
        k_spring = omega * omega
        c_damp = max(1.0, min(40.0, cfg.spring_damping))
        gravity = 2350.0 * (0.75 + 0.25 * size_scale)

        # Sub-step integration keeps high spring_freq (up to 12 Hz) unconditionally stable even at 30 fps
        substeps = 4 if dt > 0.012 else 2
        sdt = dt / substeps

        target_x = 0.0
        target_angle = 0.0
        if band_active:
            target_x = self.groove_side * (7.5 + energy * 18.0) * (0.35 + 0.65 * horiz_link)
            target_x += math.sin(self.time * 7.5) * energy * 5.5
            target_angle = -self.groove_side * (4.5 + energy * 14.0)

        for _ in range(substeps):
            # Vertical jump physics
            self.vy += gravity * sdt
            self.y_offset += self.vy * sdt
            if self.y_offset > 0.0:
                impact = abs(self.vy)
                self.y_offset = 0.0
                self.vy = 0.0
                if impact > 65.0 and squash_max > 0.01:
                    self.v_squash -= min(7.2, (impact / 66.0) * (0.5 + squash_max * 1.45))

            # Target squash driven by real envelope & squash_amount
            if band_active:
                target_squash = -energy * squash_max if self.y_offset >= -4.0 else min(0.34, squash_max * 0.48)
            else:
                breath_speed = 1.8 if self.silence_timer > 4.5 else 2.6
                target_squash = math.sin(self.time * breath_speed) * min(0.045, max(0.015, squash_max * 0.14))

            # Damped harmonic oscillator for squash
            a_sq = k_spring * (target_squash - self.squash) - c_damp * self.v_squash
            self.v_squash += a_sq * sdt
            self.squash = max(-0.62, min(0.55, self.squash + self.v_squash * sdt))

            # Snappy sway & tilt spring (30% stiffness ratio keeps side-to-side dancing crisp!)
            k_sway = max(45.0, k_spring * 0.30)
            c_sway = max(5.0, c_damp * 0.85)
            self.vx += (k_sway * (target_x - self.x_offset) - c_sway * self.vx) * sdt
            self.x_offset += self.vx * sdt

            self.v_angle += (k_sway * 1.35 * (target_angle - self.angle) - c_sway * self.v_angle) * sdt
            self.angle = max(-26.0, min(26.0, self.angle + self.v_angle * sdt))

        # Pose state machine
        if self.hype_timer > 0.0:
            self.hype_timer = max(0.0, self.hype_timer - dt)

        if self.blink_duration > 0.0:
            self.blink_duration = max(0.0, self.blink_duration - dt)
        else:
            self.blink_timer -= dt
            if self.blink_timer <= 0.0:
                self.blink_duration = 0.14
                self.blink_timer = random.uniform(2.4, 5.2)

        # Continuous beak open/close oscillation for ducks while audio is active
        if self.character.key in ("coin_coin", "duck_loulou", "duck_daisy") and band_active and energy > 0.08:
            self.talk_timer += dt * (1.2 + energy * 1.7)
            if self.talk_timer >= 0.14:
                self.talk_timer = 0.0
                self.groove_side *= -1
        else:
            self.talk_timer = 0.0

        if self.silence_timer > 4.8:
            self.state = "sleep"
            self.zzz_timer -= dt
            if self.zzz_timer <= 0.0:
                self._spawn_particle("zzz", cfg.color)
                self.zzz_timer = 1.35
        elif self.hype_timer > 0.0 or self.y_offset < -20.0:
            self.state = "hype"
        elif band_active and energy > 0.08:
            self.state = "groove_left" if self.groove_side < 0 else "groove_right"
        elif self.blink_duration > 0.0:
            self.state = "blink"
        else:
            self.state = "idle"

        # Custom multi-frame GIF/spritesheet animation pacing
        if not self.character.is_builtin and len(self.character.frames) > 1:
            speed_mult = 0.5 if not band_active else (1.0 + energy * 2.8)
            self.custom_frame_timer += dt * speed_mult
            dur = self.character.frame_durations[self.custom_frame_idx % len(self.character.frame_durations)]
            if self.custom_frame_timer >= dur:
                self.custom_frame_timer -= dur
                self.custom_frame_idx = (self.custom_frame_idx + 1) % len(self.character.frames)

        self.beat_flash = max(0.0, self.beat_flash - dt * 4.0)

        # Update particles
        alive_particles: List[Particle] = []
        for p in self.particles:
            p.life -= dt
            if p.life > 0:
                p.x += (p.vx + math.sin(self.time * 4.5 + p.wobble_phase) * 12.0) * dt
                p.y += p.vy * dt
                if p.kind != "zzz":
                    p.vy += 26.0 * dt
                alive_particles.append(p)
        self.particles = alive_particles

        # Update beat rings
        alive_rings: List[BeatRing] = []
        for r in self.rings:
            r.life -= dt
            if r.life > 0:
                progress = 1.0 - (r.life / r.max_life)
                r.radius = 18.0 + (r.max_radius - 18.0) * (1.0 - (1.0 - progress) ** 2)
                alive_rings.append(r)
        self.rings = alive_rings

    def _draw_particle(self, surface: pygame.Surface, cx: float, cy: float, p: Particle, transparent_mode: bool) -> None:
        alpha = max(0, min(255, int(255 * (p.life / p.max_life))))
        if alpha < 25:
            return
        px = int(cx + p.x)
        py = int(cy + p.y)
        s = max(1, int(round(3 * p.size)))
        col = p.color

        # Alpha-blended crisp particle (works identically in Stage AND per-pixel alpha Bureau mode!)
        pad = s * 5 + 6
        ps = pygame.Surface((pad * 2, pad * 2), pygame.SRCALPHA)
        rgba = (*col, alpha)
        ox, oy = pad, pad
        if p.kind == "spark":
            pygame.draw.rect(ps, rgba, (ox - s * 2, oy - 1, s * 4 + 1, 3))
            pygame.draw.rect(ps, rgba, (ox - 1, oy - s * 2, 3, s * 4 + 1))
            pygame.draw.rect(ps, (255, 255, 255, alpha), (ox - 1, oy - 1, 3, 3))
        elif p.kind == "zzz":
            pygame.draw.line(ps, rgba, (ox - s, oy - s), (ox + s, oy - s), 2)
            pygame.draw.line(ps, rgba, (ox + s, oy - s), (ox - s, oy + s), 2)
            pygame.draw.line(ps, rgba, (ox - s, oy + s), (ox + s, oy + s), 2)
        elif p.kind == "note1":
            pygame.draw.ellipse(ps, rgba, (ox - s - 1, oy, s + 3, s + 1))
            pygame.draw.rect(ps, rgba, (ox + 1, oy - s * 3, 2, s * 3 + 2))
            pygame.draw.polygon(ps, rgba, [(ox + 2, oy - s * 3), (ox + s * 2 + 2, oy - s * 2), (ox + 2, oy - s * 2 + 1)])
        else:
            pygame.draw.ellipse(ps, rgba, (ox - s - 2, oy + 1, s + 2, s))
            pygame.draw.ellipse(ps, rgba, (ox + s, oy - 1, s + 2, s))
            pygame.draw.rect(ps, rgba, (ox - 1, oy - s * 3, 2, s * 3 + 2))
            pygame.draw.rect(ps, rgba, (ox + s * 2 + 1, oy - s * 3 - 2, 2, s * 3 + 2))
            pygame.draw.polygon(
                ps,
                rgba,
                [
                    (ox - 1, oy - s * 3),
                    (ox + s * 2 + 3, oy - s * 3 - 2),
                    (ox + s * 2 + 3, oy - s * 3 + 1),
                    (ox - 1, oy - s * 3 + 3),
                ],
            )
        surface.blit(ps, (px - pad, py - pad))

    def draw(
        self,
        surface: pygame.Surface,
        anchor_x: int,
        ground_y: int,
        cfg: PetConfig,
        sig: PetAudioSignal,
        show_effects: bool = True,
        transparent_mode: bool = False,
        selected: bool = False,
    ) -> pygame.Rect:
        """Render shadow, beat rings, resized & opacity-adjusted 2D sprite, and particles."""
        if self.character is None or not cfg.visible:
            return pygame.Rect(anchor_x - 52, ground_y - 110, 104, 110)

        # Beat rings on ground plane
        if show_effects and not transparent_mode:
            for r in self.rings:
                alpha = int(170 * (r.life / r.max_life) * (cfg.opacity / 100.0))
                if alpha > 8:
                    rx = int(r.radius)
                    ry = max(7, int(r.radius * 0.28))
                    ring_surf = pygame.Surface((rx * 2 + 6, ry * 2 + 6), pygame.SRCALPHA)
                    pygame.draw.ellipse(ring_surf, (*r.color, alpha), (3, 3, rx * 2, ry * 2), width=2)
                    surface.blit(ring_surf, (anchor_x - rx - 3, ground_y - ry - 3))

        # Selection ring on floor in stage mode
        if selected and not transparent_mode:
            sw = max(84, min(260, int(cfg.image_size * 0.85)))
            sh = max(22, int(sw * 0.25))
            spot = pygame.Surface((sw + 6, sh + 6), pygame.SRCALPHA)
            pygame.draw.ellipse(spot, (*cfg.color, 85), (3, 3, sw, sh), width=2)
            surface.blit(spot, (anchor_x - sw // 2 - 3, ground_y - sh // 2 - 2))

        # Ground shadow
        if not transparent_mode:
            height_factor = max(0.42, 1.0 + self.y_offset / 180.0)
            shadow_w = int(cfg.image_size * 0.62 * height_factor * (1.0 - self.squash * 0.35))
            shadow_h = max(8, int(shadow_w * 0.19))
            shadow_alpha = int(110 * height_factor * (cfg.opacity / 100.0))
            if shadow_w > 4 and shadow_alpha > 4:
                shadow_surf = pygame.Surface((shadow_w + 4, shadow_h + 4), pygame.SRCALPHA)
                pygame.draw.ellipse(shadow_surf, (8, 8, 18, shadow_alpha), (2, 2, shadow_w, shadow_h))
                surface.blit(shadow_surf, (int(anchor_x + self.x_offset - shadow_w // 2 - 2), ground_y - shadow_h // 2))

        # Pick active sprite frame (honor per-pet horizontal flip_x & custom beat flip)
        base_frame = self.character.get_frame(self.state, self.custom_frame_idx)
        do_flip = bool(cfg.flip_x) ^ (not self.character.is_builtin and self.custom_flip_x)
        if do_flip:
            base_frame = pygame.transform.flip(base_frame, True, False)

        # Compute target pixel size from cfg.image_size + squash_amount + horizontal_link!
        bw, bh = base_frame.get_size()
        norm_scale = cfg.image_size / max(1, max(bw, bh))
        target_w = bw * norm_scale
        target_h = bh * norm_scale

        scale_y = max(0.38, min(1.58, 1.0 + self.squash))
        horiz_link = max(0.0, min(1.50, cfg.horizontal_link / 100.0))
        # When squashed down (squash < 0), horizontal expands proportionally to horizontal_link!
        scale_x = max(0.45, min(1.85, 1.0 - self.squash * horiz_link))

        tw = max(8, int(round(target_w * scale_x)))
        th = max(8, int(round(target_h * scale_y)))

        if self.character.is_pixel_art and abs(self.angle) < 1.5:
            transformed = pygame.transform.scale(base_frame, (tw, th))
        else:
            scaled = (
                pygame.transform.scale(base_frame, (tw, th))
                if self.character.is_pixel_art
                else pygame.transform.smoothscale(base_frame, (tw, th))
            )
            transformed = pygame.transform.rotate(scaled, self.angle) if abs(self.angle) >= 0.4 else scaled

        # Apply per-pet opacity (6~100%) directly to per-pixel RGBA alpha channel
        # (works identically on Stage AND per-pixel alpha UpdateLayeredWindow Bureau overlays!)
        if cfg.opacity < 99.5:
            alpha_byte = int(255 * max(0.06, min(1.0, cfg.opacity / 100.0)))
            transformed = transformed.copy()
            transformed.fill((255, 255, 255, alpha_byte), special_flags=pygame.BLEND_RGBA_MULT)

        # Tiny high-frequency vibrato
        vib_x = 0.0
        if cfg.freq_min >= 1800.0 and sig.energy > 0.30:
            vib_x = math.sin(self.time * 58.0) * (sig.energy - 0.30) * 6.0

        draw_cx = int(anchor_x + self.x_offset + vib_x)
        draw_bottom = int(ground_y + self.y_offset + 5)
        rect = transformed.get_rect(midbottom=(draw_cx, draw_bottom))
        surface.blit(transformed, rect)

        if show_effects:
            for p in self.particles:
                self._draw_particle(surface, draw_cx, draw_bottom - target_h * 0.45, p, transparent_mode)

        return rect
