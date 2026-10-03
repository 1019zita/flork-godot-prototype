import type { Vec2 } from "./types";

export const add = (a: Vec2, b: Vec2): Vec2 => ({ x: a.x + b.x, y: a.y + b.y });
export const subtract = (a: Vec2, b: Vec2): Vec2 => ({
  x: a.x - b.x,
  y: a.y - b.y,
});
export const scale = (value: Vec2, amount: number): Vec2 => ({
  x: value.x * amount,
  y: value.y * amount,
});
export const length = (value: Vec2): number => Math.hypot(value.x, value.y);

export function isFiniteVec(value: Vec2): boolean {
  return Number.isFinite(value.x) && Number.isFinite(value.y);
}

export function clampMagnitude(value: Vec2, max: number): Vec2 {
  const magnitude = length(value);
  if (!Number.isFinite(magnitude) || magnitude === 0 || magnitude <= max) {
    return { ...value };
  }
  return scale(value, max / magnitude);
}

export function projectLength(value: Vec2, min: number, max: number): Vec2 {
  const magnitude = length(value);
  if (!Number.isFinite(magnitude) || magnitude < 1e-6) {
    return { x: 0, y: min };
  }
  const projected = Math.min(max, Math.max(min, magnitude));
  return scale(value, projected / magnitude);
}

export function dot(a: Vec2, b: Vec2): number {
  return a.x * b.x + a.y * b.y;
}

export function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}
