# ハードウェア構成（論理図・設計案）


```text
J1 USB-C（PD充電器）                  J2 USB-C（PC）
  CC1/CC2 ──┐                         CC1/CC2 ──┐
            └── CCポート選択（0Ω / JP）─────────┘
                       │ PC14/PC15
                       ▼
                 CH32X035G8R6 ←── J2 D+/D−（CDC / ISP）
                   │    │    │
                   │    │    └── SDI（SWD）・BOOT/RESET候補・GPIO
                   │    └── ADC監視候補（J1/J2 VBUS別々）
                   └── I²C ── INA226 ── INA_ALERT（MCU＋外部）

J1 VBUS ────────────────────────── PD_VBUS 外部出力
J2 VBUS ──┬────────────────────── PC_VBUS 外部出力（推奨案）
           └── 本体入力保護・広入力電圧変換 ── 3V3（MCU/INA226）

独立計測： I_IN ─── R010 ─── I_OUT
                     └─ Kelvin検出線 ─┐
外部シャント EXT+ / EXT− ──────────────┤ 検出線選択 → INA226 IN+/IN−
外部電圧 V_SENSE ─────────────────────→ INA226 VBUS
GNDは共通。J1 VBUS、J2 VBUS、計測経路は基板上で直結しない。
```

PC_VBUSの外部端子化は、PC側PPSを外部負荷に利用するための推奨実装。USB①/②間に電力切替スイッチを設けず、ユーザーが必要な電源だけ配線する。端子名は仮称。

### 動作モード

| 条件 | 動作目標 |
|---|---|
| J2のみ、CC選択J1（標準） | USB CDC・ISP・汎用MCU・独立計測。J2は通常5V。 |
| J1＋J2、CC選択J1（標準） | PCから本体給電・CDC、J1をPPS制御。 |
| J2のみ、CC選択J2 | PCがPPS Source対応なら、1本のケーブルで給電・データ・PPS交渉。 |
| J1＋J2、CC選択J2 | J2をPPS制御。J1はPD交渉せず、Rdによって通常5Vが出る可能性がある。 |
| J1のみ | 通常本体は停止。J1 VBUSが出る可能性がある。 |
| J2給電消失 | MCU/INA226は停止する可能性がある。J1出力の物理遮断は保証しない。 |

PCがPPSを受電できることと、PPSを供給できることは別。Source_CapabilitiesにPPS APDOが存在する場合だけPPS要求を許可する。USB-A–Cは通常5V/USBデータ用でありPC側PPSを前提としない。


## KiCad階層シート案
| ブロック | シート候補 | 役割 |
|---|---|---|
| B01 | mcu_core.kicad_sch | MCU、ピン予約、デカップリング |
| B02 | power.kicad_sch | J2本体給電、保護、3V3 |
| B03 | usb_pd.kicad_sch | J1/J2、CC、Rd、ESD、USBデータ |
| B04 | debug.kicad_sch | BOOT/RESET、SDI |
| B05 | measurement.kicad_sch | INA226、R010、切替、ALERT、V_SENSE |
| B06 | vbus_monitor.kicad_sch | J1/J2 ADC監視候補、非給電安全 |
| B07 | expansion.kicad_sch | GPIO、電力端子、テストポイント |

シート名・分割は案。設計対象の境界を示し、既存KiCadファイルがあることを意味しない。
