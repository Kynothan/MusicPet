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
from .themes import get_theme


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    kind: str  # "note1", "note2", "spark", "star", "heart", "confetti", "zzz"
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

        # Dance choreography & lip-sync state
        self.groove_side: int = random.choice((-1, 1))
        self.groove_timer: float = 0.0
        self.groove_phase: float = random.uniform(0.0, 1.0)
        self.dance_move: str = "bounce"  # "bounce" | "double_hop" | "headbang" | "shimmy" | "shuffle"
        self.beats_in_move: int = 0
        self.move_beat_limit: int = random.randint(4, 7)
        self.beat_streak: int = 0
        self.since_last_beat: float = 9.0
        self.fever_timer: float = 0.0
        self.queued_hop_power: float = 0.0
        self.land_pause_timer: float = 0.0
        self.dance_flip_x: bool = False
        self.flip_cooldown: float = 0.0

        # 360-degree airborne spin state
        self.spin_timer: float = 0.0
        self.spin_duration: float = 0.34
        self.spin_dir: int = 1

        # Ambient idle life & walking stroll before falling asleep
        self.idle_action_timer: float = random.uniform(0.9, 1.8)
        self.idle_walk_offset: float = 0.0
        self.idle_walk_dir: int = random.choice((-1, 1))
        self.idle_walk_timer: float = 0.0
        self.walk_cycle: float = 0.0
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
        self.squash: float = 0.0  # <0 = squashed vertically, >0 = stretched vertically
        self.v_squash: float = 0.0

        # Effects
        self.particles: List[Particle] = []
        self.rings: List[BeatRing] = []
        self.beat_flash: float = 0.0

    def _palette(self, base_col: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
        th = get_theme()
        if th.key == "midnight":
            return [
                base_col,
                _mix(base_col, (255, 255, 255), 0.35),
                _mix(base_col, (120, 238, 255), 0.4),
                (255, 224, 96),
            ]
        p = th.particle_palette
        return [p[0], p[1], p[2], _mix(base_col, p[3], 0.55)]

    def _pick_next_dance_move(self, freq_min: float) -> str:
        moves = ["bounce", "double_hop", "headbang", "shimmy", "shuffle"]
        if freq_min < 200.0:
            # Bass pets favor headbang, double_hop, bounce
            weights = [3, 3, 4, 2, 2]
        elif freq_min >= 1800.0:
            # Treble pets favor shimmy, double_hop, shuffle
            weights = [2, 3, 1, 4, 3]
        else:
            weights = [3, 3, 2, 3, 3]
        candidates = [(m, w) for m, w in zip(moves, weights, strict=True) if m != self.dance_move]
        total = sum(w for _, w in candidates)
        r = random.uniform(0.0, total)
        acc = 0.0
        for m, w in candidates:
            acc += w
            if r <= acc:
                return m
        return "bounce"

    def set_character(self, character: Optional[SpriteCharacter]) -> None:
        self.character = character
        self.custom_frame_idx = 0
        self.custom_frame_timer = 0.0
        self.custom_flip_x = False
        self.dance_flip_x = False
        self.flip_cooldown = 0.0
        self.spin_timer = 0.0
        self.queued_hop_power = 0.0
        self.land_pause_timer = 0.0
        self.idle_walk_timer = 0.0
        self.idle_walk_offset = 0.0
        if character is not None:
            self.silence_timer = 0.0
            self.y_offset = 0.0
            self.vy = -195.0
            self.v_squash = 2.4

    def trigger_pet_poke(
        self,
        base_col: Tuple[int, int, int] = (92, 242, 255),
        allow_spin: bool = True,
    ) -> None:
        if self.character is None:
            return
        self.silence_timer = 0.0
        self.idle_walk_timer = 0.0
        self.queued_hop_power = 0.0
        if self.y_offset >= -8.0:
            self.vy = -265.0
        self.v_squash = 2.6
        self.hype_timer = 0.28
        self.groove_side *= -1
        self.dance_flip_x = not self.dance_flip_x
        self.flip_cooldown = 0.8
        if allow_spin:
            self.spin_timer = self.spin_duration
            self.spin_dir = self.groove_side
        else:
            self.spin_timer = 0.0
        self._spawn_particle("heart", (255, 102, 178))
        self._spawn_particle("heart", (255, 138, 198))
        for _ in range(3):
            self._spawn_particle(random.choice(("star", "spark")), base_col)
        sig_p = get_theme().signature_particle
        if sig_p:
            self._spawn_particle(sig_p, base_col)

    def _spawn_particle(self, kind: str, base_col: Tuple[int, int, int]) -> None:
        if len(self.particles) > 38:
            return
        th = get_theme()
        if kind == "zzz":
            self.particles.append(
                Particle(
                    x=random.uniform(22.0, 34.0),
                    y=random.uniform(-6.0, 6.0),
                    vx=random.uniform(10.0, 18.0),
                    vy=random.uniform(-28.0, -20.0),
                    life=1.7,
                    max_life=1.7,
                    kind="zzz",
                    color=th.zzz_color,
                    size=random.uniform(0.90, 1.18),
                    wobble_phase=random.uniform(0, math.tau),
                )
            )
            return

        if kind == "heart":
            self.particles.append(
                Particle(
                    x=random.uniform(-26.0, 26.0),
                    y=random.uniform(-14.0, 8.0),
                    vx=random.uniform(-24.0, 24.0),
                    vy=random.uniform(-74.0, -48.0),
                    life=random.uniform(0.85, 1.25),
                    max_life=1.25,
                    kind="heart",
                    color=base_col,
                    size=random.uniform(0.9, 1.2),
                    wobble_phase=random.uniform(0, math.tau),
                )
            )
            return

        if kind in ("petal", "snowflake", "leaf"):
            self.particles.append(
                Particle(
                    x=random.uniform(-38.0, 38.0),
                    y=random.uniform(-18.0, 12.0),
                    vx=random.uniform(-26.0, 26.0),
                    vy=random.uniform(-54.0, -28.0),
                    life=random.uniform(1.0, 1.55),
                    max_life=1.55,
                    kind=kind,
                    color=random.choice(th.particle_palette),
                    size=random.uniform(0.9, 1.25),
                    wobble_phase=random.uniform(0, math.tau),
                )
            )
            return

        if kind == "confetti":
            confetti_cols = list(th.confetti_palette)
            angle = random.uniform(-math.pi * 0.92, -math.pi * 0.08)
            speed = random.uniform(62.0, 128.0)
            self.particles.append(
                Particle(
                    x=random.uniform(-28.0, 28.0),
                    y=random.uniform(-12.0, 16.0),
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed - 18.0,
                    life=random.uniform(0.65, 1.15),
                    max_life=1.15,
                    kind="confetti",
                    color=random.choice(confetti_cols),
                    size=random.uniform(0.8, 1.25),
                    wobble_phase=random.uniform(0, math.tau),
                )
            )
            return

        angle = random.uniform(-math.pi * 0.85, -math.pi * 0.15)
        speed = random.uniform(46.0, 98.0)
        self.particles.append(
            Particle(
                x=random.uniform(-34.0, 34.0),
                y=random.uniform(-14.0, 16.0),
                vx=math.cos(angle) * speed * 0.78,
                vy=math.sin(angle) * speed - 18.0,
                life=random.uniform(0.70, 1.22),
                max_life=1.22,
                kind=kind,
                color=random.choice(self._palette(base_col)),
                size=random.uniform(0.85, 1.18),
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

    def _try_ground_hop(self, power: float, squash_kick: float) -> bool:
        if self.y_offset >= -2.0 and self.land_pause_timer <= 0.0:
            self.y_offset = 0.0
            self.vy = -power
            self.v_squash += squash_kick
            return True
        return False

    def _maybe_flip(self, spd: float, min_interval: float = 1.2) -> None:
        if self.flip_cooldown <= 0.0:
            self.dance_flip_x = not self.dance_flip_x
            self.flip_cooldown = min_interval / max(0.5, spd)

    def _step_peak_choreography(
        self,
        cfg: PetConfig,
        energy: float,
        peak_strength: float,
        squash_max: float,
        horiz_link: float,
        size_scale: float,
        spd: float,
        imp_scale: float,
        fever_boost: float,
        is_grounded: bool,
    ) -> None:
        """Apply beat impulse, dance-move selection, spin-jumps, and celebration particles."""
        self.groove_side *= -1
        self.groove_timer = 0.0
        self.since_last_beat = 0.0
        self.beat_streak += 1
        self.beats_in_move += 1
        self.beat_flash = min(1.0, 0.55 + peak_strength * 0.42)

        if self.beat_streak >= 4:
            self.fever_timer = 2.4

        # Switch choreography smoothly every 5-8 beats
        if self.beats_in_move >= self.move_beat_limit:
            self.dance_move = self._pick_next_dance_move(cfg.freq_min)
            self.beats_in_move = 0
            self.move_beat_limit = random.randint(5, 8)

        hop_power = (
            (145.0 + peak_strength * 155.0 + energy * 38.0)
            * (0.72 + 0.28 * size_scale)
            * fever_boost
            * (0.72 + 0.28 * spd)
        )

        # Trigger 360-degree celebratory spin-jump on huge drops or every 8th beat (when enabled & grounded)
        do_spin = (
            cfg.allow_spin
            and is_grounded
            and self.spin_timer <= 0.0
            and (
                (peak_strength > 0.78 and random.random() < 0.35)
                or (self.beat_streak > 0 and self.beat_streak % 8 == 0)
            )
        )
        if do_spin:
            self.spin_duration = max(0.28, min(0.52, 0.38 / max(0.6, spd)))
            self.spin_timer = self.spin_duration
            self.spin_dir = self.groove_side
            hop_power *= 1.12
            self.hype_timer = 0.26
            self._maybe_flip(spd, 1.0)
            for _ in range(3):
                self._spawn_particle("star", cfg.color)
            for _ in range(3):
                self._spawn_particle("confetti", cfg.color)

        # Move-specific impulses (smooth, musical, never jittery; all jumps push off from ground!)
        if self.dance_move == "headbang":
            self._try_ground_hop(hop_power * 0.65, -(1.8 + peak_strength * 2.4) * (0.4 + squash_max * 1.2))
            self.v_angle += self.groove_side * (62.0 + peak_strength * 72.0) * imp_scale
            self.vx += self.groove_side * (22.0 + peak_strength * 34.0) * (0.4 + 0.6 * horiz_link) * imp_scale
        elif self.dance_move == "shuffle":
            self._try_ground_hop(hop_power * 0.82, (1.4 + peak_strength * 2.6) * (0.4 + squash_max * 1.2))
            self.vx += self.groove_side * (64.0 + peak_strength * 82.0) * (0.45 + 0.55 * horiz_link) * imp_scale
            self.v_angle += self.groove_side * (48.0 + peak_strength * 62.0) * imp_scale
            if peak_strength > 0.52:
                self._maybe_flip(spd, 1.3)
        elif self.dance_move == "shimmy":
            self._try_ground_hop(hop_power * 0.76, (1.5 + peak_strength * 2.6) * (0.4 + squash_max * 1.25))
            self.vx += self.groove_side * (48.0 + peak_strength * 58.0) * (0.4 + 0.6 * horiz_link) * imp_scale
            self.v_angle += self.groove_side * (52.0 + peak_strength * 64.0) * imp_scale
            self._maybe_flip(spd, 1.4)
        else:
            # "bounce" or "double_hop"
            did_hop = self._try_ground_hop(hop_power, (1.6 + peak_strength * 3.1) * (0.4 + squash_max * 1.3))
            self.vx += self.groove_side * (42.0 + peak_strength * 58.0) * (0.4 + 0.6 * horiz_link) * imp_scale
            self.v_angle += self.groove_side * (44.0 + peak_strength * 62.0) * imp_scale
            if self.dance_move == "double_hop" and did_hop and not do_spin and (self.beats_in_move % 2 == 0):
                # Occasional cheeky second mini-hop right after landing!
                self.queued_hop_power = hop_power * 0.56

        if (
            self.character is not None
            and not self.character.is_builtin
            and len(self.character.frames) == 1
            and peak_strength > 0.50
            and self.flip_cooldown <= 0.0
        ):
            self.custom_flip_x = not self.custom_flip_x
            self.flip_cooldown = 1.1 / max(0.5, spd)

        if peak_strength > 0.40 or energy > 0.48 or self.fever_timer > 0.0:
            self.hype_timer = max(self.hype_timer, 0.18)
            self._spawn_beat_ring(peak_strength, cfg.color, cfg.image_size)
            sig_p = get_theme().signature_particle
            if cfg.freq_min >= 1800.0:
                self._spawn_particle(random.choice(("spark", "star")), cfg.color)
                if peak_strength > 0.60:
                    self._spawn_particle("note1", cfg.color)
            else:
                self._spawn_particle(random.choice(("note1", "note2")), cfg.color)
                if peak_strength > 0.68 or self.fever_timer > 0.0:
                    self._spawn_particle(random.choice(("spark", "star")), cfg.color)
                if self.fever_timer > 0.0 and random.random() < 0.28:
                    self._spawn_particle("confetti", cfg.color)
            if sig_p and random.random() < 0.55:
                self._spawn_particle(sig_p, cfg.color)

    def _step_idle_behavior(self, dt: float, cfg: PetConfig, squash_max: float, size_scale: float, spd: float) -> None:
        """Drive cute ambient walking & fidgets while awake and waiting for music (0.7s..6.8s)."""
        self.groove_timer = 0.0
        if not (0.7 < self.silence_timer < 6.8):
            self.idle_walk_timer = 0.0
            return

        max_walk = 44.0 * size_scale
        if self.idle_walk_timer > 0.0:
            self.idle_walk_timer = max(0.0, self.idle_walk_timer - dt)
            walk_speed = 36.0 * (0.65 + 0.35 * size_scale)
            self.idle_walk_offset += self.idle_walk_dir * walk_speed * dt
            if self.idle_walk_offset >= max_walk:
                self.idle_walk_offset = max_walk
                self.idle_walk_dir = -1
            elif self.idle_walk_offset <= -max_walk:
                self.idle_walk_offset = -max_walk
                self.idle_walk_dir = 1
            self.dance_flip_x = self.idle_walk_dir < 0
            self.walk_cycle = (self.walk_cycle + dt * 7.8) % math.tau
            return

        self.idle_action_timer -= dt
        if self.idle_action_timer > 0.0:
            return

        act = random.choices(("walk", "look", "stretch", "mini_hop"), weights=(6, 2, 1, 1), k=1)[0]
        if act == "walk":
            if self.idle_walk_offset > max_walk * 0.55:
                self.idle_walk_dir = -1
            elif self.idle_walk_offset < -max_walk * 0.55:
                self.idle_walk_dir = 1
            else:
                self.idle_walk_dir = random.choice((-1, 1))
            self.idle_walk_timer = random.uniform(1.2, 2.3)
            self.dance_flip_x = self.idle_walk_dir < 0
            self.idle_action_timer = random.uniform(0.8, 1.6)
        elif act == "look":
            self._maybe_flip(spd, 1.0)
            self.v_angle += random.choice((-1, 1)) * 22.0
            self.idle_action_timer = random.uniform(1.0, 1.9)
        elif act == "stretch":
            self.v_squash += 1.6 * (0.4 + squash_max)
            self.blink_duration = 0.16
            self.idle_action_timer = random.uniform(1.1, 2.0)
        else:
            if self.y_offset >= -1.0:
                self.y_offset = 0.0
                self.vy = -140.0 * (0.75 + 0.25 * size_scale)
                self.v_squash += 1.5
                self._spawn_particle("spark", cfg.color)
            self.idle_action_timer = random.uniform(1.0, 1.8)

    def _step_spring_physics(
        self,
        dt: float,
        cfg: PetConfig,
        band_active: bool,
        is_idle_walking: bool,
        energy: float,
        squash_max: float,
        horiz_link: float,
        size_scale: float,
        spd: float,
    ) -> None:
        """Sub-step damped harmonic oscillator integration for jump, squash, sway, and tilt."""
        eff_spring_freq = max(1.0, min(12.0, cfg.spring_freq * (0.75 + 0.25 * spd)))
        omega = math.tau * eff_spring_freq
        k_spring = omega * omega
        c_damp = max(1.0, min(40.0, cfg.spring_damping))
        gravity = (1650.0 + 450.0 * spd) * (0.75 + 0.25 * size_scale)
        max_jump_h = 38.0 * (0.72 + 0.28 * size_scale)

        substeps = 4 if dt > 0.012 else 2
        sdt = dt / substeps

        target_x = 0.0
        target_angle = 0.0
        if band_active:
            if self.dance_move == "shuffle":
                target_x = self.groove_side * (11.0 + energy * 18.0) * (0.4 + 0.6 * horiz_link)
                target_angle = -self.groove_side * (5.0 + energy * 12.0)
            elif self.dance_move == "shimmy":
                wiggle_w = 9.5 * spd
                target_x = (
                    self.groove_side * (6.0 + energy * 11.0) + math.sin(self.time * wiggle_w) * energy * 7.0
                ) * (0.35 + 0.65 * horiz_link)
                target_angle = math.sin(self.time * wiggle_w) * (4.0 + energy * 9.0)
            elif self.dance_move == "headbang":
                target_x = self.groove_side * (3.5 + energy * 8.0) * (0.35 + 0.65 * horiz_link)
                target_angle = -self.groove_side * (6.0 + energy * 13.0)
            else:
                target_x = self.groove_side * (6.5 + energy * 14.0) * (0.35 + 0.65 * horiz_link)
                target_x += math.sin(self.time * (5.0 * spd)) * energy * 4.5
                target_angle = -self.groove_side * (4.0 + energy * 11.5)
        elif is_idle_walking:
            target_angle = math.sin(self.walk_cycle) * 7.5

        for _ in range(substeps):
            if self.y_offset < 0.0 or self.vy < 0.0:
                self.vy += gravity * sdt
                self.y_offset += self.vy * sdt
                if self.y_offset < -max_jump_h:
                    self.y_offset = -max_jump_h
                    if self.vy < 0.0:
                        self.vy = 0.0
                if self.y_offset >= 0.0:
                    impact = abs(self.vy)
                    self.y_offset = 0.0
                    self.vy = 0.0
                    self.land_pause_timer = max(self.land_pause_timer, 0.065 / max(0.65, spd))
                    if impact > 55.0 and squash_max > 0.01:
                        self.v_squash -= min(6.2, (impact / 76.0) * (0.5 + squash_max * 1.35))

            if band_active:
                rhythm_pulse = abs(math.sin(self.groove_phase * math.pi))
                if self.dance_move == "headbang":
                    sq_drive = energy * (0.80 + 0.28 * rhythm_pulse)
                else:
                    sq_drive = energy * (0.72 + 0.22 * rhythm_pulse)
                target_squash = -sq_drive * squash_max if self.y_offset >= -4.0 else min(0.30, squash_max * 0.45)
            elif is_idle_walking:
                target_squash = -abs(math.cos(self.walk_cycle)) * min(0.08, max(0.03, squash_max * 0.20))
            else:
                breath_speed = 1.6 if self.silence_timer > 7.0 else 2.6
                target_squash = math.sin(self.time * breath_speed) * min(0.045, max(0.016, squash_max * 0.15))

            a_sq = k_spring * (target_squash - self.squash) - c_damp * self.v_squash
            self.v_squash += a_sq * sdt
            self.squash = max(-0.58, min(0.45, self.squash + self.v_squash * sdt))

            k_sway = max(28.0, k_spring * (0.14 + 0.06 * spd))
            c_sway = max(5.5, c_damp * 0.90)
            self.vx += (k_sway * (target_x - self.x_offset) - c_sway * self.vx) * sdt
            self.x_offset = max(-20.0 * size_scale, min(20.0 * size_scale, self.x_offset + self.vx * sdt))

            self.v_angle += (k_sway * 1.20 * (target_angle - self.angle) - c_sway * self.v_angle) * sdt
            self.angle = max(-24.0, min(24.0, self.angle + self.v_angle * sdt))

    def _step_pose_state(
        self, dt: float, cfg: PetConfig, band_active: bool, is_idle_walking: bool, energy: float, spd: float
    ) -> None:
        """Advance blink/talk/sleep timers, resolve sprite pose state, and step custom GIF frames."""
        if self.character is None:
            return
        if self.hype_timer > 0.0:
            self.hype_timer = max(0.0, self.hype_timer - dt)

        if self.blink_duration > 0.0:
            self.blink_duration = max(0.0, self.blink_duration - dt)
        else:
            self.blink_timer -= dt
            if self.blink_timer <= 0.0:
                self.blink_duration = 0.14
                self.blink_timer = random.uniform(2.2, 4.8)

        if self.character.key in ("coin_coin", "duck_loulou", "duck_daisy") and band_active and energy > 0.08:
            self.talk_timer += dt * (1.25 + energy * 1.8)
            if self.talk_timer >= 0.13:
                self.talk_timer = 0.0
                self.groove_side *= -1
        else:
            self.talk_timer = 0.0

        if self.silence_timer > 8.0:
            self.state = "sleep"
            self.zzz_timer -= dt
            if self.zzz_timer <= 0.0:
                self._spawn_particle("zzz", cfg.color)
                self.zzz_timer = 1.35
        elif self.silence_timer > 7.0:
            self.state = "blink"
        elif self.hype_timer > 0.0 or self.y_offset < -18.0 or self.spin_timer > 0.0:
            self.state = "hype"
        elif band_active and energy > 0.08:
            self.state = "groove_left" if self.groove_side < 0 else "groove_right"
        elif is_idle_walking:
            step_s = math.sin(self.walk_cycle)
            if step_s > 0.35:
                self.state = "groove_right"
            elif step_s < -0.35:
                self.state = "groove_left"
            else:
                self.state = "blink" if self.blink_duration > 0.0 else "idle"
        elif self.blink_duration > 0.0:
            self.state = "blink"
        else:
            self.state = "idle"

        if not self.character.is_builtin and len(self.character.frames) > 1:
            speed_mult = 0.5 if not band_active else (0.8 + energy * 1.8) * spd
            self.custom_frame_timer += dt * speed_mult
            dur = self.character.frame_durations[self.custom_frame_idx % len(self.character.frame_durations)]
            if self.custom_frame_timer >= dur:
                self.custom_frame_timer -= dur
                self.custom_frame_idx = (self.custom_frame_idx + 1) % len(self.character.frames)

    def _step_effects(self, dt: float) -> None:
        """Advance beat flash, floating particles, and expanding ground rings."""
        self.beat_flash = max(0.0, self.beat_flash - dt * 4.0)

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

        alive_rings: List[BeatRing] = []
        for r in self.rings:
            r.life -= dt
            if r.life > 0:
                progress = 1.0 - (r.life / r.max_life)
                r.radius = 18.0 + (r.max_radius - 18.0) * (1.0 - (1.0 - progress) ** 2)
                alive_rings.append(r)
        self.rings = alive_rings

    def update(
        self,
        dt: float,
        cfg: PetConfig,
        sig: PetAudioSignal,
        source_active: bool,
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
        else:
            # Nothing moves in THIS pet's own frequency band → it drifts off to sleep after 8 s even
            # if its source (or another pet's source) keeps playing.
            self.silence_timer += dt

        squash_max = max(0.0, min(0.60, cfg.squash_amount / 100.0))
        horiz_link = max(0.0, min(1.50, cfg.horizontal_link / 100.0))
        size_scale = max(0.5, min(2.0, cfg.image_size / 152.0))
        spd = max(0.3, min(1.5, float(getattr(cfg, "dance_speed", 1.0))))
        imp_scale = 0.55 + 0.45 * spd

        self.since_last_beat += dt
        if self.since_last_beat > 1.35:
            self.beat_streak = 0
        if self.fever_timer > 0.0:
            self.fever_timer = max(0.0, self.fever_timer - dt)
        if not cfg.allow_spin:
            self.spin_timer = 0.0
        elif self.spin_timer > 0.0:
            self.spin_timer = max(0.0, self.spin_timer - dt)
        if self.land_pause_timer > 0.0:
            self.land_pause_timer = max(0.0, self.land_pause_timer - dt)
        if self.flip_cooldown > 0.0:
            self.flip_cooldown = max(0.0, self.flip_cooldown - dt)

        base_beat_hz = (bpm / 60.0) if bpm >= 45.0 else (1.75 + energy * 0.45)
        beat_hz = max(0.55, min(3.2, base_beat_hz * spd))
        if band_active:
            self.groove_phase = (self.groove_phase + dt * beat_hz) % 1.0

        # Fire queued ground bounce (double_hop) only AFTER visible ground-contact pause!
        if self.queued_hop_power > 0.0 and self.y_offset >= -1.0 and self.land_pause_timer <= 0.0:
            if band_active:
                q_pow = self.queued_hop_power
                self.queued_hop_power = 0.0
                self.y_offset = 0.0
                self.vy = -q_pow
                self.v_squash += 1.6 * (0.4 + squash_max * 1.2)
                self.groove_side *= -1
                self.v_angle += self.groove_side * 34.0 * imp_scale
            else:
                self.queued_hop_power = 0.0

        fever_boost = 1.08 if self.fever_timer > 0.0 else 1.0
        is_grounded = self.y_offset >= -2.0 and self.land_pause_timer <= 0.0

        if band_active:
            self.idle_walk_timer = 0.0
            self.idle_walk_offset *= math.exp(-dt * 4.5)
            if abs(self.idle_walk_offset) < 0.25:
                self.idle_walk_offset = 0.0

        if peak_hit:
            self._step_peak_choreography(
                cfg, energy, peak_strength, squash_max, horiz_link, size_scale, spd, imp_scale, fever_boost, is_grounded
            )
        elif band_active and energy > 0.09:
            raw_step = (60.0 / bpm) if bpm >= 45.0 else (0.50 - energy * 0.10)
            beat_step = max(0.32, min(0.75, raw_step / max(0.45, spd)))
            self.groove_timer += dt
            if self.groove_timer >= beat_step:
                self.groove_timer -= beat_step
                self.groove_side *= -1
                self.v_angle += self.groove_side * (18.0 + energy * 26.0) * imp_scale
                self.vx += self.groove_side * (14.0 + energy * 22.0) * (0.4 + 0.6 * horiz_link) * imp_scale
                if energy > 0.45 and random.random() < 0.28:
                    self._spawn_particle(random.choice(("note1", "spark")), cfg.color)
        else:
            self._step_idle_behavior(dt, cfg, squash_max, size_scale, spd)

        if cfg.freq_min >= 1800.0 and energy > 0.36 and random.random() < dt * energy * 7.5:
            self._spawn_particle(random.choice(("spark", "star")), cfg.color)

        is_idle_walking = (not band_active) and (self.idle_walk_timer > 0.0)
        self._step_spring_physics(
            dt, cfg, band_active, is_idle_walking, energy, squash_max, horiz_link, size_scale, spd
        )
        self._step_pose_state(dt, cfg, band_active, is_idle_walking, energy, spd)
        self._step_effects(dt)

    def _draw_particle(
        self,
        surface: pygame.Surface,
        cx: float,
        cy: float,
        p: Particle,
        transparent_mode: bool,
        p_scale: float = 1.0,
    ) -> None:
        alpha = max(0, min(255, int(255 * (p.life / p.max_life))))
        if alpha < 25:
            return
        px = int(cx + p.x * p_scale)
        py = int(cy + p.y * p_scale)
        s = max(2, int(round(3.0 * p.size * max(0.75, min(1.85, p_scale)))))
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
        elif p.kind == "star":
            # Crisp pixel-art diamond star
            r_out = s * 2 + 2
            r_in = max(2, s - 1)
            pts = [
                (ox, oy - r_out),
                (ox + r_in, oy - r_in),
                (ox + r_out, oy),
                (ox + r_in, oy + r_in),
                (ox, oy + r_out),
                (ox - r_in, oy + r_in),
                (ox - r_out, oy),
                (ox - r_in, oy - r_in),
            ]
            pygame.draw.polygon(ps, rgba, pts)
            pygame.draw.rect(ps, (255, 255, 255, alpha), (ox - 1, oy - 1, 3, 3))
        elif p.kind == "heart":
            # Cute pixel heart
            r_h = max(2, s)
            pygame.draw.circle(ps, rgba, (ox - r_h + 1, oy - 1), r_h)
            pygame.draw.circle(ps, rgba, (ox + r_h - 1, oy - 1), r_h)
            pygame.draw.polygon(
                ps,
                rgba,
                [(ox - r_h * 2 + 1, oy), (ox + r_h * 2 - 1, oy), (ox, oy + r_h * 2 + 1)],
            )
            pygame.draw.rect(ps, (255, 255, 255, min(255, alpha)), (ox - r_h, oy - r_h + 1, 2, 2))
        elif p.kind == "confetti":
            # Tumbling pixel confetti rectangle
            w_c = max(3, s + 2)
            h_c = max(2, int(abs(math.cos(self.time * 12.0 + p.wobble_phase)) * (s + 2)) + 2)
            pygame.draw.rect(ps, rgba, (ox - w_c // 2, oy - h_c // 2, w_c, h_c))
        elif p.kind == "petal":
            # Soft drifting sakura cherry-blossom petal
            w_p = max(4, s * 2 + 2)
            h_p = max(3, int(s * 1.3) + 1)
            pygame.draw.ellipse(ps, rgba, (ox - w_p // 2, oy - h_p // 2, w_p, h_p))
            pygame.draw.circle(ps, (255, 244, 248, min(255, alpha)), (ox - w_p // 5, oy - 1), max(1, s // 2))
        elif p.kind == "snowflake":
            # Crisp 6-point glacial pixel snowflake
            arm = max(3, s * 2)
            pygame.draw.line(ps, rgba, (ox - arm, oy), (ox + arm, oy), 2)
            pygame.draw.line(ps, rgba, (ox, oy - arm), (ox, oy + arm), 2)
            diag = max(2, int(arm * 0.72))
            pygame.draw.line(ps, rgba, (ox - diag, oy - diag), (ox + diag, oy + diag), 1)
            pygame.draw.line(ps, rgba, (ox - diag, oy + diag), (ox + diag, oy - diag), 1)
            pygame.draw.rect(ps, (255, 255, 255, alpha), (ox - 1, oy - 1, 3, 3))
        elif p.kind == "leaf":
            # Cozy matcha pixel leaf / warm botanical glint
            r_l = max(3, s + 1)
            pts = [(ox - r_l, oy + 1), (ox, oy - r_l), (ox + r_l, oy - 1), (ox, oy + r_l)]
            pygame.draw.polygon(ps, rgba, pts)
            pygame.draw.line(ps, (245, 255, 232, min(255, alpha)), (ox - r_l + 2, oy), (ox + r_l - 2, oy - 1), 1)
        elif p.kind == "zzz":
            pygame.draw.line(ps, rgba, (ox - s, oy - s), (ox + s, oy - s), 2)
            pygame.draw.line(ps, rgba, (ox + s, oy - s), (ox - s, oy + s), 2)
            pygame.draw.line(ps, rgba, (ox - s, oy + s), (ox + s, oy + s), 2)
        elif p.kind == "note1":
            pygame.draw.ellipse(ps, rgba, (ox - s - 1, oy, s + 3, s + 1))
            pygame.draw.rect(ps, rgba, (ox + 1, oy - s * 3, 2, s * 3 + 2))
            pygame.draw.polygon(
                ps, rgba, [(ox + 2, oy - s * 3), (ox + s * 2 + 2, oy - s * 2), (ox + 2, oy - s * 2 + 1)]
            )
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

    def _draw_bureau_theme_effects(
        self,
        surface: pygame.Surface,
        anchor_x: int,
        ground_y: int,
        cfg: PetConfig,
        sig: PetAudioSignal,
    ) -> None:
        """Render per-pixel-alpha themed Desktop Mode aura & floor accents underneath a floating pet."""
        th = get_theme()
        op = max(0.06, min(1.0, cfg.opacity / 100.0))
        cx = int(anchor_x + self.x_offset + self.idle_walk_offset)
        size = cfg.image_size
        energy = max(0.0, min(1.0, sig.energy))
        pulse = min(1.0, energy * 0.85 + self.beat_flash * 0.55)

        # 1. Soft beat-reactive ambient aura behind the pet body
        aura_r = max(28, int(size * (0.48 + pulse * 0.14)))
        aura_alpha = int((22 + pulse * 44) * op)
        if aura_alpha > 4:
            aura_s = pygame.Surface((aura_r * 2, aura_r * 2), pygame.SRCALPHA)
            aura_col = _mix(th.bureau_aura_color, th.bureau_accent_color, self.beat_flash * 0.45)
            for step in range(4, 0, -1):
                r = max(4, int(aura_r * (step / 4.0)))
                a = max(0, min(110, int(aura_alpha * (1.0 - (step - 1) * 0.23))))
                pygame.draw.circle(aura_s, (*aura_col, a), (aura_r, aura_r), r)
            surface.blit(aura_s, (cx - aura_r, ground_y - int(size * 0.46) - aura_r))

        # 2. Theme-specific floor ornament directly under the pet's feet
        height_factor = max(0.45, 1.0 + self.y_offset / 180.0)
        foot_w = max(48, int(size * 0.68 * height_factor))
        style = th.bureau_style

        if style == "cyberpunk":
            # Neon cyber floor bar + 7 tiny beat-reactive equalizer ticks
            bar_w = max(56, int(size * 0.78))
            bar_h = 3
            bar_a = int((130 + pulse * 95) * op)
            bar_s = pygame.Surface((bar_w + 12, 26), pygame.SRCALPHA)
            by = 18
            pygame.draw.rect(bar_s, (*th.bureau_floor_color, bar_a), (6, by, bar_w, bar_h), border_radius=2)
            pygame.draw.rect(
                bar_s,
                (*th.bureau_accent_color, int(bar_a * 0.75)),
                (6 + bar_w // 4, by + 4, bar_w // 2, 2),
                border_radius=1,
            )
            n_ticks = 7
            step_x = bar_w / float(n_ticks)
            for ti in range(n_ticks):
                wave = 0.35 + 0.65 * abs(math.sin(self.time * 7.5 + ti * 0.9))
                th_px = max(2, int((3 + pulse * 12) * wave))
                tx = int(6 + ti * step_x + step_x * 0.25)
                tw_px = max(2, int(step_x * 0.45))
                tcol = th.bureau_floor_color if (ti % 2 == 0) else th.bureau_accent_color
                pygame.draw.rect(bar_s, (*tcol, int(bar_a * 0.85)), (tx, by - th_px - 1, tw_px, th_px), border_radius=1)
            surface.blit(bar_s, (cx - (bar_w + 12) // 2, ground_y - 16))
        elif style == "synthwave":
            # Glowing retrowave sunset floor stripes (tapered horizontal neon bars)
            sw = max(60, int(size * 0.82))
            syn_s = pygame.Surface((sw + 8, 20), pygame.SRCALPHA)
            stripes = (
                (0, sw, 3, th.bureau_floor_color, int((135 + pulse * 85) * op)),
                (5, int(sw * 0.78), 2, th.bureau_aura_color, int((110 + pulse * 75) * op)),
                (9, int(sw * 0.56), 2, th.bureau_accent_color, int((90 + pulse * 65) * op)),
                (13, int(sw * 0.34), 1, th.bureau_accent_color, int((68 + pulse * 55) * op)),
            )
            for sy, lw, lh, col, alpha in stripes:
                lx = (sw + 8 - lw) // 2
                pygame.draw.rect(syn_s, (*col, min(230, alpha)), (lx, sy, lw, lh), border_radius=2)
            surface.blit(syn_s, (cx - (sw + 8) // 2, ground_y - 2))
        elif style == "nord":
            # Frosted ice shimmer ellipse + crisp glacial side diamonds
            sh_w = max(56, int(foot_w * 1.12))
            sh_h = max(12, int(sh_w * 0.22))
            ice_s = pygame.Surface((sh_w + 20, sh_h + 12), pygame.SRCALPHA)
            icx, icy = (sh_w + 20) // 2, (sh_h + 12) // 2
            pygame.draw.ellipse(ice_s, (*th.bureau_floor_color, int((48 + pulse * 48) * op)), (10, 6, sh_w, sh_h))
            pygame.draw.ellipse(
                ice_s, (*th.bureau_accent_color, int((125 + pulse * 85) * op)), (10, 6, sh_w, sh_h), width=2
            )
            for dx in (-(sh_w // 2 + 4), sh_w // 2 + 4):
                pts = [(icx + dx, icy - 4), (icx + dx + 4, icy), (icx + dx, icy + 4), (icx + dx - 4, icy)]
                pygame.draw.polygon(ice_s, (*th.bureau_accent_color, int((150 + pulse * 75) * op)), pts)
            surface.blit(ice_s, (cx - icx, ground_y - icy + 2))
        elif style == "minimal_dark":
            # Minimalist dark hairline floor bar + quiet obsidian shadow
            line_w = max(44, int(size * 0.62))
            min_s = pygame.Surface((line_w + 16, 16), pygame.SRCALPHA)
            mcx = (line_w + 16) // 2
            sh_a = int(78 * height_factor * op)
            pygame.draw.ellipse(min_s, (*th.bureau_shadow_color, sh_a), (8, 5, line_w, 9))
            bar_a = int((95 + pulse * 120) * op)
            active_w = max(14, int(line_w * (0.45 + 0.55 * pulse)))
            pygame.draw.rect(
                min_s,
                (*th.bureau_floor_color, min(230, bar_a)),
                (mcx - active_w // 2, 8, active_w, 2),
                border_radius=1,
            )
            surface.blit(min_s, (cx - mcx, ground_y - 6))
        elif style == "win95":
            # Classic Windows 95 miniature 3D beveled pedestal with live navy LED progress blocks
            pw = max(64, int(size * 0.80))
            ph = 14
            w95_s = pygame.Surface((pw, ph), pygame.SRCALPHA)
            a_bg = int(228 * op)
            a_hi = int(242 * op)
            a_lo = int(232 * op)
            pygame.draw.rect(w95_s, (192, 192, 192, a_bg), (0, 0, pw, ph))
            pygame.draw.line(w95_s, (255, 255, 255, a_hi), (0, 0), (pw - 1, 0), 1)
            pygame.draw.line(w95_s, (255, 255, 255, a_hi), (0, 0), (0, ph - 1), 1)
            pygame.draw.line(w95_s, (64, 64, 64, a_lo), (0, ph - 1), (pw - 1, ph - 1), 1)
            pygame.draw.line(w95_s, (64, 64, 64, a_lo), (pw - 1, 0), (pw - 1, ph - 1), 1)
            # Inner sunken progress trough + classic segmented navy blue Win95 progress blocks
            trough = pygame.Rect(4, 4, pw - 8, ph - 8)
            pygame.draw.rect(w95_s, (240, 240, 240, a_bg), trough)
            pygame.draw.line(w95_s, (128, 128, 128, a_lo), trough.topleft, (trough.right - 1, trough.top), 1)
            pygame.draw.line(w95_s, (128, 128, 128, a_lo), trough.topleft, (trough.left, trough.bottom - 1), 1)
            n_blocks = max(4, (trough.width - 2) // 7)
            lit = max(1, int(round(n_blocks * (0.2 + 0.8 * pulse))))
            for bi in range(min(n_blocks, lit)):
                bx = trough.left + 2 + bi * 7
                if bx + 5 <= trough.right - 1:
                    pygame.draw.rect(w95_s, (0, 0, 128, a_hi), (bx, trough.top + 1, 5, trough.height - 2))
            surface.blit(w95_s, (cx - pw // 2, ground_y - 3))
        else:
            # Midnight / Sakura / Matcha: soft theme-tinted shadow + delicate glowing rim
            sh_h = max(10, int(foot_w * 0.21))
            sh_s = pygame.Surface((foot_w + 8, sh_h + 8), pygame.SRCALPHA)
            sh_a = int((76 if style == "sakura" else 92) * height_factor * op)
            pygame.draw.ellipse(sh_s, (*th.bureau_shadow_color, sh_a), (4, 4, foot_w, sh_h))
            rim_a = int((78 + pulse * 96) * op)
            pygame.draw.ellipse(sh_s, (*th.bureau_floor_color, min(215, rim_a)), (4, 4, foot_w, sh_h), width=2)
            surface.blit(sh_s, (cx - (foot_w + 8) // 2, ground_y - (sh_h + 8) // 2 + 2))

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
        bureau_effects: bool = False,
    ) -> pygame.Rect:
        """Render shadow, beat rings, resized & opacity-adjusted 2D sprite, and particles."""
        if self.character is None or not cfg.visible:
            return pygame.Rect(anchor_x - 52, ground_y - 110, 104, 110)

        # Themed Desktop Mode (Mode Bureau) aura & floor ornament
        if show_effects and transparent_mode and bureau_effects:
            self._draw_bureau_theme_effects(surface, anchor_x, ground_y, cfg, sig)

        # Beat rings on ground plane (Stage mode + themed Desktop Mode; skipped in OBS Chroma Key)
        if show_effects and (not transparent_mode or bureau_effects):
            for r in self.rings:
                alpha = int((155 if transparent_mode else 170) * (r.life / r.max_life) * (cfg.opacity / 100.0))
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
                surface.blit(
                    shadow_surf,
                    (
                        int(anchor_x + self.x_offset + self.idle_walk_offset - shadow_w // 2 - 2),
                        ground_y - shadow_h // 2,
                    ),
                )

        # Pick active sprite frame (honor per-pet horizontal flip_x, dance turns & custom beat flip)
        base_frame = self.character.get_frame(self.state, self.custom_frame_idx)
        extra_flip = self.dance_flip_x if self.character.is_builtin else (self.dance_flip_x ^ self.custom_flip_x)
        do_flip = bool(cfg.flip_x) ^ extra_flip
        if do_flip:
            base_frame = pygame.transform.flip(base_frame, True, False)

        # Compute target pixel size from cfg.image_size + squash_amount + horizontal_link!
        bw, bh = base_frame.get_size()
        norm_scale = cfg.image_size / max(1, max(bw, bh))
        target_w = bw * norm_scale
        target_h = bh * norm_scale

        eff_squash = self.squash * 0.35 if self.spin_timer > 0.0 else self.squash
        scale_y = max(0.42, min(1.36, 1.0 + eff_squash))
        horiz_link = max(0.0, min(1.50, cfg.horizontal_link / 100.0))
        # When squashed down (squash < 0), horizontal expands proportionally to horizontal_link!
        scale_x = max(0.50, min(1.55, 1.0 - eff_squash * horiz_link))

        tw = max(8, int(round(target_w * scale_x)))
        th = max(8, int(round(target_h * scale_y)))

        # Combine spring tilt angle with smooth 360-degree spin-jump angle when active!
        total_angle = self.angle
        if self.spin_timer > 0.0 and self.spin_duration > 0.0:
            prog = 1.0 - (self.spin_timer / self.spin_duration)
            eased = 1.0 - (1.0 - prog) ** 2
            total_angle += self.spin_dir * 360.0 * eased

        rotated = False
        if self.character.is_pixel_art and abs(total_angle) < 1.5:
            transformed = pygame.transform.scale(base_frame, (tw, th))
        else:
            scaled = (
                pygame.transform.scale(base_frame, (tw, th))
                if self.character.is_pixel_art
                else pygame.transform.smoothscale(base_frame, (tw, th))
            )
            if abs(total_angle) >= 0.4:
                transformed = pygame.transform.rotate(scaled, total_angle)
                rotated = True
            else:
                transformed = scaled

        # Apply per-pet opacity (6~100%) directly to per-pixel RGBA alpha channel
        # (works identically on Stage AND per-pixel alpha UpdateLayeredWindow Bureau overlays!)
        if cfg.opacity < 99.5:
            alpha_byte = int(255 * max(0.06, min(1.0, cfg.opacity / 100.0)))
            transformed = transformed.copy()
            transformed.fill((255, 255, 255, alpha_byte), special_flags=pygame.BLEND_RGBA_MULT)

        # Tiny high-frequency vibrato + subtle continuous groove micro-bob + idle walking footsteps
        vib_x = 0.0
        if cfg.freq_min >= 1800.0 and sig.energy > 0.28:
            vib_x = math.sin(self.time * 58.0) * (sig.energy - 0.28) * 5.0
        groove_bob = 0.0
        if sig.active and self.y_offset >= -1.0 and self.land_pause_timer <= 0.0 and sig.energy > 0.08:
            groove_bob = -abs(math.sin(self.groove_phase * math.pi)) * min(3.5, sig.energy * 4.0)
        walk_bob = 0.0
        if (not sig.active) and self.idle_walk_timer > 0.0 and self.y_offset >= -1.0:
            walk_bob = -abs(math.sin(self.walk_cycle)) * 4.5 * max(0.6, min(1.5, cfg.image_size / 152.0))

        draw_cx = int(anchor_x + self.x_offset + self.idle_walk_offset + vib_x)
        draw_bottom = int(ground_y + self.y_offset + groove_bob + walk_bob + 5)

        # Anchor rotated sprites around their visual body center so 45/135-deg spin boxes never shoot upward!
        if rotated:
            rect = transformed.get_rect(center=(draw_cx, draw_bottom - th // 2))
        else:
            rect = transformed.get_rect(midbottom=(draw_cx, draw_bottom))

        # Hard visual safety clamp: never let extreme hype, spins, or big sizes leave the visible surface!
        bounds = surface.get_clip()
        if bounds.width <= 0 or bounds.height <= 0:
            bounds = surface.get_rect()
        safe = bounds.inflate(-4, -4) if (bounds.width > 12 and bounds.height > 12) else bounds
        if rect.width <= safe.width:
            if rect.left < safe.left:
                rect.left = safe.left
            elif rect.right > safe.right:
                rect.right = safe.right
        if rect.height <= safe.height:
            if rect.top < safe.top:
                rect.top = safe.top
            elif rect.bottom > safe.bottom:
                rect.bottom = safe.bottom

        surface.blit(transformed, rect)

        # Visual effects can be switched off, but the sleepy "zzz" particles always stay visible
        effect_particles = self.particles if show_effects else [p for p in self.particles if p.kind == "zzz"]
        if effect_particles:
            # Anchor particles cleanly near the pet's head/top and scale proportionally with pet size!
            p_scale = max(0.55, min(2.2, target_h / 152.0))
            head_y = rect.top + target_h * 0.16
            # Keep visible headroom even when a large/fullscreen pet sits against the top edge
            min_head_y = safe.top + min(safe.height * 0.28, 46.0 * min(1.4, p_scale))
            origin_y = max(head_y, min_head_y)
            origin_x = max(safe.left + 20.0, min(safe.right - 20.0, float(rect.centerx)))
            for p in effect_particles:
                self._draw_particle(surface, origin_x, origin_y, p, transparent_mode, p_scale=p_scale)

        return rect
