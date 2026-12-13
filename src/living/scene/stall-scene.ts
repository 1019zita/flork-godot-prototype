import { angleOf, distance, pointInPolygon, sub, wrapAngle, type Vec2 } from "../core/math";
import type { CharacterMotor, MotorEnvironment } from "../motion/motor";
import { ARMS, SIDES, type Side } from "../rig/flork-model";
import { spriteHit, type SpriteStore } from "../render/images";
import { Prop, type PropId, type PropSpec } from "./props";

/**
 * 摊位场景布局（世界单位 = 母版 SVG 单位）。
 *
 * 旧方案里每个状态都要单独校准“角色站哪、桌子在哪、道具在哪”，坐标散落在几十个常量里；
 * 这里只有一份布局：角色、桌子、道具都在同一个世界坐标系里，动作只引用语义点（石头、手电、桌沿）。
 */
export const WORLD = { width: 292, height: 269 } as const;

export const TABLE = {
  sprite: "table" as const,
  imageSize: { x: 1427, y: 747 },
  scale: 0.14,
  /** 贴图左上角的世界坐标。 */
  origin: { x: 146 - 713.5 * 0.14, y: 152.3 - 77 * 0.14 },
};

const tableY = (imageY: number): number => TABLE.origin.y + imageY * TABLE.scale;
const tableX = (imageX: number): number => TABLE.origin.x + imageX * TABLE.scale;

export const LAYOUT = {
  /** 桌面后沿（不透明区域的最高处）：它之上的东西不会被桌子挡住。 */
  backEdgeY: tableY(77),
  /** 桌面前沿。 */
  frontEdgeY: tableY(268),
  /** 桌布覆盖的水平范围。 */
  spanX: [tableX(150), tableX(1278)] as const,
  /** 桌面（透视四边形）。 */
  tabletop: [
    { x: tableX(330), y: tableY(88) },
    { x: tableX(1120), y: tableY(88) },
    { x: tableX(1185), y: tableY(268) },
    { x: tableX(255), y: tableY(268) },
  ] as const,
  /** 角色脚底所在地面（桌子后方）。 */
  floorY: tableY(77) + 64.3,
  homeX: 120,
  minX: 45,
  maxX: 247,
  /** A 字招牌立在桌子左前方的地上。 */
  sign: { at: { x: 44, y: tableY(667) }, scale: 0.09, base: { x: 205, y: 318 } },
} as const;

export const PROP_SPECS: Record<PropId, PropSpec> = {
  stone: {
    id: "stone",
    sprite: "stone",
    scale: 0.105,
    grip: { x: 183, y: 245 },
    axis: 0,
    home: { x: 186, y: 176.6 },
    homeAngle: 0,
    holdAim: 0,
    points: { center: { x: 183, y: 140 }, top: { x: 175, y: 45 } },
  },
  flashlight: {
    id: "flashlight",
    sprite: "flashlight",
    scale: 0.11,
    grip: { x: 140, y: 106 },
    axis: Math.atan2(-19, 120),
    home: { x: 152, y: 171 },
    homeAngle: -Math.atan2(-19, 120),
    holdAim: -0.35,
    points: { lens: { x: 300, y: 84 } },
  },
  magnifier: {
    id: "magnifier",
    sprite: "magnifier",
    scale: 0.095,
    grip: { x: 68, y: 232 },
    axis: Math.atan2(115 - 232, 148 - 68),
    home: { x: 106, y: 173 },
    homeAngle: 0.8,
    holdAim: -1.1,
    points: { lens: { x: 148, y: 115 } },
    lensRadius: 70,
  },
};

const BEAM_LENGTH = 44;
const BEAM_HALF_ANGLE = 0.3;

export interface Beam {
  origin: Vec2;
  angle: number;
  length: number;
  halfAngle: number;
}

export class StallScene {
  readonly props: Record<PropId, Prop>;
  /** 每只手当前画在桌子前（true）还是桌子后（false）。 */
  readonly handOver: Record<Side, boolean> = { L: false, R: false };
  sprites: SpriteStore | null = null;

  constructor() {
    this.props = {
      stone: new Prop(PROP_SPECS.stone),
      flashlight: new Prop(PROP_SPECS.flashlight),
      magnifier: new Prop(PROP_SPECS.magnifier),
    };
  }

  attachSprites(store: SpriteStore): void {
    this.sprites = store;
    for (const prop of Object.values(this.props)) prop.sprite = store.get(prop.spec.sprite);
  }

  /** 角色运动层需要知道的环境：地面、活动范围、手如何绕过桌沿。 */
  environment(): MotorEnvironment {
    return {
      floorY: LAYOUT.floorY,
      minX: LAYOUT.minX,
      maxX: LAYOUT.maxX,
      routeHand: (side, goal, motor) => this.routeHand(side, goal, motor),
    };
  }

  inTableSpan(x: number): boolean {
    return x > LAYOUT.spanX[0] && x < LAYOUT.spanX[1];
  }

  onTabletop(p: Vec2): boolean {
    return pointInPolygon(p, LAYOUT.tabletop);
  }

  /** 这只手的目标是否要求手在桌子前面（伸向桌面或拿着东西在胸前）。 */
  private wantsOver(side: Side, goal: Vec2, motor: CharacterMotor): boolean {
    if (motor.mode !== "ground") return false;
    if (motor.handGoal(side).kind === "auto") return false;
    return this.inTableSpan(goal.x) && goal.y > LAYOUT.backEdgeY - 40;
  }

  /**
   * 手部路径：如果手要从桌子后面换到桌子前面（或反过来），必须先抬过桌沿。
   * 这是“空间逻辑”的显式规则——旧方案里手穿过桌面的错误在这里不可能发生。
   */
  routeHand(side: Side, goal: Vec2, motor: CharacterMotor): Vec2 {
    const end = motor.handEnd(side);
    const want = this.wantsOver(side, goal, motor);
    if (want === this.handOver[side]) return goal;
    if (end.y > LAYOUT.backEdgeY - 3 && this.inTableSpan(end.x)) {
      // 路径点取在桌沿上方、肩部前方约 0.6 臂长处：既越过桌沿，又保证手臂舒展可达（不会缩成一团）。
      const shoulder = motor.geometry.shoulders[side];
      const y = Math.min(LAYOUT.backEdgeY - 9, shoulder.y + 4);
      const reach = ARMS[side].length * motor.scale * 0.62;
      const dx = Math.sqrt(Math.max(0, reach * reach - (y - shoulder.y) ** 2));
      const forward = Math.sign(goal.x - shoulder.x) || motor.mirror;
      return { x: shoulder.x + forward * Math.max(dx, 15 * motor.scale), y };
    }
    return goal;
  }

  update(dt: number, motor: CharacterMotor): void {
    for (const side of SIDES) {
      const end = motor.handEnd(side);
      const want = this.wantsOver(side, motor.handTarget(side), motor);
      // 只在手高过桌沿（或不在桌子范围内）时切换层级，切换瞬间没有任何重叠，所以不会“跳层”。
      if (end.y < LAYOUT.backEdgeY - 1 || !this.inTableSpan(end.x) || motor.mode !== "ground") this.handOver[side] = want;
    }
    const facing = motor.channel("facing");
    for (const prop of Object.values(this.props)) {
      prop.update(dt, prop.holder ? motor.handEnd(prop.holder) : null, facing);
    }
    // 手电照到石头：石头透光（翡翠行的“打灯看种水”）。
    const beam = this.beam();
    const stone = this.props.stone;
    if (beam) {
      const center = stone.point("center");
      const d = distance(center, beam.origin);
      const off = Math.abs(wrapAngle(angleOf(sub(center, beam.origin)) - beam.angle));
      stone.glowTarget = d < beam.length && off < beam.halfAngle * 1.2 ? 1 : 0;
    } else {
      stone.glowTarget = 0;
    }
  }

  beam(): Beam | null {
    const light = this.props.flashlight;
    if (!light.on) return null;
    return { origin: light.point("lens"), angle: light.forwardAngle(), length: BEAM_LENGTH, halfAngle: BEAM_HALF_ANGLE };
  }

  /** 桌子是否被点中（alpha 命中；没有贴图时用包围盒）。 */
  hitTable(p: Vec2, pad: number): boolean {
    const sprite = this.sprites?.get(TABLE.sprite) ?? null;
    const ix = (p.x - TABLE.origin.x) / TABLE.scale;
    const iy = (p.y - TABLE.origin.y) / TABLE.scale;
    if (sprite) return spriteHit(sprite, ix, iy, pad / TABLE.scale);
    return ix > 145 && ix < 1281 && iy > 77 && iy < 669;
  }

  /** 被点中的道具（只考虑桌上的；拿在手里的随角色一起命中）。 */
  hitProp(p: Vec2, pad: number): PropId | null {
    for (const prop of Object.values(this.props)) {
      const local = prop.toImage(p);
      if (prop.sprite) {
        if (spriteHit(prop.sprite, local.x, local.y, pad / prop.spec.scale)) return prop.spec.id;
      } else if (distance(p, prop.pos) < 10 + pad) {
        return prop.spec.id;
      }
    }
    return null;
  }

  hitSign(p: Vec2, pad: number): boolean {
    const sprite = this.sprites?.get("sign") ?? null;
    if (!sprite) return false;
    const s = LAYOUT.sign;
    return spriteHit(sprite, (p.x - s.at.x) / s.scale + s.base.x, (p.y - s.at.y) / s.scale + s.base.y, pad / s.scale);
  }
}
