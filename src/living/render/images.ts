/**
 * 场景贴图与 alpha 命中掩码。
 *
 * 手绘道具、桌子、气泡仍沿用用户的 PNG 资产；角色本体则完全由 rig 现算。
 * 每张图在加载时下采样出一张 alpha 掩码，用于“只有点到不透明像素才可交互”的鼠标穿透判定。
 */

export interface Sprite {
  readonly url: string;
  readonly image: CanvasImageSource;
  readonly width: number;
  readonly height: number;
  /** 1/MASK_STEP 分辨率的 alpha 掩码（0–255）。 */
  readonly mask: Uint8Array;
  readonly maskWidth: number;
  readonly maskHeight: number;
}

const MASK_STEP = 4;

export async function loadSprite(url: string): Promise<Sprite> {
  const image = new Image();
  image.decoding = "async";
  image.src = url;
  await image.decode();
  const width = image.naturalWidth;
  const height = image.naturalHeight;
  const maskWidth = Math.max(1, Math.ceil(width / MASK_STEP));
  const maskHeight = Math.max(1, Math.ceil(height / MASK_STEP));
  const canvas = document.createElement("canvas");
  canvas.width = maskWidth;
  canvas.height = maskHeight;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  const mask = new Uint8Array(maskWidth * maskHeight);
  if (ctx) {
    ctx.drawImage(image, 0, 0, maskWidth, maskHeight);
    const data = ctx.getImageData(0, 0, maskWidth, maskHeight).data;
    for (let i = 0; i < mask.length; i += 1) mask[i] = data[i * 4 + 3];
  }
  return { url, image, width, height, mask, maskWidth, maskHeight };
}

/** 图像像素坐标处的不透明度（0–1）。 */
export function spriteAlpha(sprite: Sprite, x: number, y: number): number {
  const mx = Math.floor(x / MASK_STEP);
  const my = Math.floor(y / MASK_STEP);
  if (mx < 0 || my < 0 || mx >= sprite.maskWidth || my >= sprite.maskHeight) return 0;
  return sprite.mask[my * sprite.maskWidth + mx] / 255;
}

/** 带外扩半径的命中：中心或四邻域任一点不透明即算命中。 */
export function spriteHit(sprite: Sprite, x: number, y: number, padPx: number, threshold = 0.35): boolean {
  if (spriteAlpha(sprite, x, y) >= threshold) return true;
  if (padPx <= 0) return false;
  return (
    spriteAlpha(sprite, x + padPx, y) >= threshold ||
    spriteAlpha(sprite, x - padPx, y) >= threshold ||
    spriteAlpha(sprite, x, y + padPx) >= threshold ||
    spriteAlpha(sprite, x, y - padPx) >= threshold
  );
}

export class SpriteStore {
  private readonly sprites = new Map<string, Sprite>();

  async loadAll(urls: Readonly<Record<string, string>>): Promise<void> {
    await Promise.all(
      Object.entries(urls).map(async ([key, url]) => {
        try {
          this.sprites.set(key, await loadSprite(url));
        } catch (error) {
          console.warn(`[living] sprite ${key} failed to load`, error);
        }
      }),
    );
  }

  get(key: string): Sprite | null {
    return this.sprites.get(key) ?? null;
  }
}
