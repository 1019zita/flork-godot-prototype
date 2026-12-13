import tableUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/table_gray_cloth.png";
import stoneUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/raw_stone_gray_handdrawn.png";
import flashlightUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/flashlight_handdrawn.png";
import magnifierUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/magnifier.png";
import signUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/sign_browse_freely.png";
import bubbleGoodUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/bubble_looks_good.png";
import bubbleOopsUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/bubble_oops.png";
import bubbleWaitingUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/bubble_waiting_handdrawn.png";
import dustUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/effect_stone_dust.png";
import sparkleUrl from "../../../assets/flork-asset-pack/png/handdrawn_v2/effect_green_sparkle.png";

/**
 * 纵切使用的手绘资产（只读引用用户资产包，不复制、不改写）。
 * 角色本体不在这里：它由 rig 实时生成。
 */
export const LIVING_SPRITES = {
  table: tableUrl,
  stone: stoneUrl,
  flashlight: flashlightUrl,
  magnifier: magnifierUrl,
  sign: signUrl,
  bubbleGood: bubbleGoodUrl,
  bubbleOops: bubbleOopsUrl,
  bubbleWaiting: bubbleWaitingUrl,
  dust: dustUrl,
  sparkle: sparkleUrl,
} as const;

export type SpriteKey = keyof typeof LIVING_SPRITES;
