import { REST_CURVE_POSE } from "../character-rig";
import type { BossStateDefinition, BossStateId } from "./boss-state-schema";

export { BOSS_STATE_IDS, type BossStateId } from "./boss-state-schema";

/** Static production key poses; unspecified objects retain the saved mother scene. */
export const BOSS_STATES: BossStateDefinition[] = [
  {
    id: "waiting_idle",
    label: "等客中 / Waiting",
    description: "摊后佛系等客，左手自然垂在身前握蒲扇搭在桌沿，原石和工具保留母版陈列。小凳放在桌边，状态安静，可继续接呼吸与摇扇循环。",
    objects: {
      small_stool: { transform: { x: -22, y: 133.57, scale: 1.15 }, layer: "props" },
      hand_fan: {
        transform: { rotation: -38 }, layer: "held",
        grip: { hand: "hand_left", anchor: { x: -5.2, y: 6.85 } },
      },
      bubble_waiting: { transform: { x: 112, y: 5 } },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: 0.6, armLeftShoulder: -16, armLeftElbow: -100 },
  },
  {
    id: "checking_stone",
    label: "看料 / Checking Stone",
    description: "老板身体前倾向原石，举着放大镜贴近眼前看料；左臂自然伸向电子秤旁撑桌；原石留在保存位置，手电筒与电子秤留在桌面。",
    characterOffset: { x: 0, y: 2 },
    objects: {
      marker: { hidden: true },
      magnifier: {
        transform: { rotation: 0 }, layer: "held",
        grip: { hand: "hand_right", anchor: { x: -5.775, y: 6.5175 } },
      },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: 10, armRightShoulder: 23, armRightElbow: 98, armLeftShoulder: 14, armLeftElbow: -27 },
  },
  {
    id: "cutting_stone",
    label: "切石中 / Cutting Stone",
    description: "右手扶料送向右侧切割机，左手撑在身前桌面稳定姿态，刀口石屑与额侧汗滴强调紧张感。仅将原石平移到进刀处，不改其保存尺寸。",
    characterOffset: { x: 0, y: 2 },
    objects: {
      raw_stone: { transform: { x: 89, y: 65.5 } },
      marker: { hidden: true },
      flashlight: { hidden: true },
      stone_cutter: { transform: { x: 111, y: 67, scale: 1.25 } },
      bubble_cutting: { transform: { x: 132, y: 10 } },
      fx_stone_dust: { transform: { x: 104, y: 54 } },
      fx_sweat_drop: { transform: { x: 104, y: 25, scale: 0.7, rotation: -18 } },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: 12, armLeftShoulder: -16, armLeftElbow: -55, armRightShoulder: -24, armRightElbow: 114 },
  },
  {
    id: "marking_stone",
    label: "画切线 / Marking Stone",
    description: "右手握记号笔，笔尖触到母版原石上沿；左手从身前自然扶住原石左侧。保留电子秤，暂时隐藏无关手电筒。",
    objects: {
      flashlight: { hidden: true },
      marker: {
        transform: { rotation: 10 }, layer: "held",
        grip: { hand: "hand_right", anchor: { x: 2.6, y: -2.18 } },
      },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: 8, armRightShoulder: -24, armRightElbow: 142, armLeftShoulder: -24, armLeftElbow: -84 },
  },
  {
    id: "polishing_jade",
    label: "抛光收尾 / Polishing Jade",
    description: "身体微倾在玉石托盘上做成品收尾，右手轻按托盘中的玉件，左手撑在托盘左侧桌面；浅绿成品与余料置于右侧。使用现有托盘作简化加工场景，不虚构磨机。",
    objects: {
      raw_stone: { hidden: true }, marker: { hidden: true }, flashlight: { hidden: true },
      jade_tray: { transform: { x: 78, y: 70 } },
      jade_polished_light_green: { transform: { x: 105, y: 65.5 } },
      jade_pebbles: { transform: { x: 124, y: 72 } },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: 7, armRightShoulder: 22, armRightElbow: 82, armLeftShoulder: -16, armLeftElbow: -55 },
  },
  {
    id: "opened_green_success",
    label: "出绿了！ / Green Hit",
    description: "高举出绿原石，另一只手扬起庆祝；出绿气泡与绿色星光形成清楚的胜利姿态。",
    objects: {
      raw_stone: { hidden: true }, marker: { hidden: true }, flashlight: { hidden: true },
      raw_stone_open_green: {
        transform: { rotation: 12 }, layer: "held",
        grip: { hand: "hand_right", anchor: { x: -4, y: 6.5 } },
      },
      bubble_opened_green: { transform: { x: 74, y: -4 } },
      fx_green_sparkle: { transform: { x: 141, y: 29 } },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: -4, armRightShoulder: -122, armRightElbow: 46, armLeftShoulder: 42, armLeftElbow: 130 },
  },
  {
    id: "failed_cut",
    label: "切垮了 / Failed Cut",
    description: "老板垂手发愣，原石切垮成碎石散在桌面；乌云、冷汗和“垮了”气泡表达失落。不用出绿石冒充失败结果。",
    objects: {
      raw_stone: { hidden: true },
      marker: { hidden: true }, flashlight: { hidden: true },
      fx_stone_dust: { transform: { x: 72, y: 66, scale: 1.5, rotation: -8 } },
      jade_pebbles: { transform: { x: 99, y: 72, rotation: -12 } },
      bubble_oops: { transform: { x: 123, y: 12 } },
      fx_dark_cloud: { transform: { x: 71, y: -3 } },
      fx_sweat_drop: { transform: { x: 97, y: 24, scale: 0.65, rotation: -15 } },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: -5, armRightShoulder: 8, armRightElbow: 6, armLeftShoulder: -8, armLeftElbow: -12 },
  },
  {
    id: "closing_shop",
    label: "准备收摊 / Closing Shop",
    description: "疲惫托腮，另一手垂着蒲扇，台面工具暂收、成品归入托盘。没有新增下班气泡，以收拾后的台面和倦姿表达收尾。",
    objects: {
      raw_stone: { hidden: true }, marker: { hidden: true }, flashlight: { hidden: true },
      small_stool: { transform: { x: 42, y: 123, scale: 1.15 } },
      jade_tray: { transform: { x: 76, y: 71 } },
      hand_fan: {
        transform: { rotation: 46 }, layer: "held",
        grip: { hand: "hand_right", anchor: { x: -5.2, y: 6.85 } },
      },
    },
    pose: { ...REST_CURVE_POSE, torsoBend: -5, armLeftShoulder: -28, armLeftElbow: -145, armRightShoulder: 10, armRightElbow: 8 },
  },
];

export function getBossState(id: string): BossStateDefinition {
  const state = BOSS_STATES.find((entry) => entry.id === id);
  if (!state) throw new Error(`Unknown boss state: ${id}`);
  return state;
}

export function isBossStateId(id: string): id is BossStateId {
  return BOSS_STATES.some((state) => state.id === id);
}
