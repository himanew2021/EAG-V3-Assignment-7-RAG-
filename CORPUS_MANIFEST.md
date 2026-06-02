# Corpus Manifest — Session 7 RAG (domain: BLDC / FOC motor control)

51 own documents under `sandbox/corpus/` (raw PDFs gitignored; converted `.md` indexed).
Plus the 5 provided papers in `sandbox/papers/` → **56 total corpus items**.

Format: `filename` → one-line description → source URL.

## Texas Instruments — gate / FOC drivers
| File | Description | Source |
|---|---|---|
| drv8301_datasheet.md | 3-phase gate driver + dual current-shunt amp + buck | https://www.ti.com/lit/ds/symlink/drv8301.pdf |
| drv8302_datasheet.md | 3-phase gate driver, dual shunt amps | https://www.ti.com/lit/ds/symlink/drv8302.pdf |
| drv8305_datasheet.md | 3-phase smart gate driver (automotive) | https://www.ti.com/lit/ds/symlink/drv8305.pdf |
| drv8311_datasheet.md | 3-phase PWM motor driver | https://www.ti.com/lit/ds/symlink/drv8311.pdf |
| drv8312_datasheet.md | 3-phase PWM power-stage motor driver | https://www.ti.com/lit/ds/symlink/drv8312.pdf |
| drv8313_datasheet.md | Triple half-bridge motor driver | https://www.ti.com/lit/ds/symlink/drv8313.pdf |
| drv8316_datasheet.md | 3-phase integrated MOSFET driver | https://www.ti.com/lit/ds/symlink/drv8316.pdf |
| drv8323_datasheet.md | 3-phase smart gate driver, configurable dead-time | https://www.ti.com/lit/ds/symlink/drv8323.pdf |
| drv8350_datasheet.md | 100-V 3-phase smart gate driver | https://www.ti.com/lit/ds/symlink/drv8350.pdf |
| drv8353_datasheet.md | 100-V 3-phase smart gate driver, current sense | https://www.ti.com/lit/ds/symlink/drv8353.pdf |
| drv8412_datasheet.md | Dual full-bridge PWM motor driver | https://www.ti.com/lit/ds/symlink/drv8412.pdf |
| drv10983_datasheet.md | 3-phase sensorless BLDC motor driver | https://www.ti.com/lit/ds/symlink/drv10983.pdf |
| mct8316a_datasheet.md | 3-phase sensorless trapezoidal BLDC driver | https://www.ti.com/lit/ds/symlink/mct8316a.pdf |
| mcf8316a_datasheet.md | 3-phase sensorless FOC BLDC driver | https://www.ti.com/lit/ds/symlink/mcf8316a.pdf |

## Texas Instruments — current-sense amplifiers
| File | Description | Source |
|---|---|---|
| ina181_datasheet.md | Bidirectional current-sense amplifier | https://www.ti.com/lit/ds/symlink/ina181.pdf |
| ina210_datasheet.md | Voltage-output current-sense amplifier | https://www.ti.com/lit/ds/symlink/ina210.pdf |
| ina240_currentsense_datasheet.md | High-CMRR current-sense amp (PWM rejection) | https://www.ti.com/lit/ds/symlink/ina240.pdf |
| ina241a_datasheet.md | Enhanced-PWM-rejection current-sense amp | https://www.ti.com/lit/ds/symlink/ina241a.pdf |
| ina253_datasheet.md | Integrated-shunt current-sense amplifier | https://www.ti.com/lit/ds/symlink/ina253.pdf |
| ina293_datasheet.md | High-voltage current-sense amplifier | https://www.ti.com/lit/ds/symlink/ina293.pdf |

## Texas Instruments — isolated/half-bridge gate drivers & app notes
| File | Description | Source |
|---|---|---|
| ucc21520_datasheet.md | Isolated dual-channel gate driver | https://www.ti.com/lit/ds/symlink/ucc21520.pdf |
| ucc27211_datasheet.md | High-side/low-side gate driver | https://www.ti.com/lit/ds/symlink/ucc27211.pdf |
| ucc27714_datasheet.md | 600-V high-side/low-side gate driver | https://www.ti.com/lit/ds/symlink/ucc27714.pdf |
| ti_an_sloa294_motordrive.md | App note: motor-drive design | https://www.ti.com/lit/an/sloa294/sloa294.pdf |
| ti_an_slva959_currentsense_layout.md | App note: current-sense PCB layout | https://www.ti.com/lit/an/slva959a/slva959a.pdf |

## STMicroelectronics
| File | Description | Source |
|---|---|---|
| st_rm0440_stm32g4_reference_manual.md | STM32G4 reference manual (HRTIM/ADC/CORDIC/COMP) | https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf |
| st_an4013_stm32_timers_intro.md | App note: STM32 timers introduction | https://www.st.com/resource/en/application_note/an4013-introduction-to-timers-for-stm32-mcus-stmicroelectronics.pdf |
| st_an4076_two_three_shunt_current_sensing.md | App note: 2/3-shunt current sensing in 3-phase inverters | https://www.st.com/resource/en/application_note/an4076-two-or-three-shunt-resistor-based-current-sensing-circuit-design-in-3phase-inverters-stmicroelectronics.pdf |
| st_an4277_pwm_shutdown_motorcontrol_deadtime.md | App note: PWM shutdown / dead-time for motor control | https://www.st.com/resource/en/application_note/an4277-using-stm32-device-pwm-shutdown-features-for-motor-control-and-digital-power-conversion-stmicroelectronics.pdf |
| st_an5089_mc_sdk_overview.md | App note: STM32 Motor-Control SDK overview | https://www.st.com/resource/en/application_note/an5089-stm32-mc-sdk-overview-stmicroelectronics.pdf |
| st_um1052_pmsm_foc_sdk.md | User manual: PMSM single/dual FOC SDK | https://www.st.com/resource/en/user_manual/um1052-stm32f-pmsm-singledual-foc-sdk-v43-stmicroelectronics.pdf |
| st_um1053_foc_advanced_dev_guide.md | User manual: FOC library advanced developer guide | https://www.st.com/resource/en/user_manual/cd00298482-advanced-developers-guide-for-stm32f-mcus-pmsm-singledual-foc-library-stmicroelectronics.pdf |
| st_um1945_foc_6step_nucleo.md | User manual: FOC + 6-step Nucleo motor control | https://www.st.com/resource/en/user_manual/um1945-stm32-nucleo-packs--motor-control-foc-and-6step-solutions-for-threephase-lowvoltage-and-lowcurrent-motors-stmicroelectronics.pdf |
| st_um2197_esc_bldc_pmsm.md | User manual: ESC for BLDC/PMSM 3-phase brushless | https://www.st.com/resource/en/user_manual/um2197-electronic-speed-controller-for-bldc-and-pmsm-three-phase-brushless-motor-stmicroelectronics.pdf |
| st_um2538_foc_motorcontrol_pack.md | User manual: FOC motor-control pack | https://www.st.com/resource/en/user_manual/um2538-stm32-motorcontrol-pack-using-the-foc-algorithm-for-threephase-lowvoltage-and-lowcurrent-motor-evaluation-stmicroelectronics.pdf |

## NXP
| File | Description | Source |
|---|---|---|
| nxp_an1914_sensorless_bemf_bldc.md | App note: 3-phase sensorless back-EMF BLDC control | https://www.nxp.com/docs/en/application-note/AN1914.pdf |
| nxp_an5327_singleshunt_pmsm_foc.md | App note: single-shunt PMSM FOC | https://www.nxp.com/docs/en/application-note/AN5327.pdf |
| nxp_an12235_sensorless_pmsm_foc.md | App note: sensorless PMSM FOC (S32K) | https://www.nxp.com/docs/en/application-note/AN12235.pdf |
| nxp_an12435_sensorless_bldc.md | App note: sensorless BLDC (S32K144) | https://www.nxp.com/docs/en/application-note/AN12435.pdf |
| nxp_an13000_sensorless_bldc.md | App note: sensorless BLDC (S32K116) | https://www.nxp.com/docs/en/application-note/AN13000.pdf |
| nxp_pmsmug_foc_pmsm_bldc.md | User guide: FOC of 3-phase PMSM/BLDC (MCUXpresso) | https://www.nxp.com/docs/en/user-guide/PMSMMKV31UG_rev0.pdf |

## Microchip
| File | Description | Source |
|---|---|---|
| microchip_an1078_sensorless_foc_pmsm.md | AN1078: sensorless FOC of a PMSM | https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/01078B.pdf |
| microchip_an1292_sensorless_foc.md | AN1292: sensorless FOC for PMSM | https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/01292A.pdf |
| microchip_an2520_sensorless_foc_pll_fluxweakening.md | AN2520: sensorless FOC, PLL estimator + flux weakening | https://ww1.microchip.com/downloads/aemDocuments/documents/MCU32/ApplicationNotes/ApplicationNotes/AN2520-Sensorless-Field-Oriented-Control-for-a-Permanent-Magnet-Synchronous-Motor-Using-a-PLL-Estimator-and-Equation-based-Flux-Weakening-DS00002520.pdf |
| microchip_tb3220_sensorless_foc_appliances.md | TB3220: sensorless FOC for appliances | https://ww1.microchip.com/downloads/en/DeviceDoc/TB3220-Sensorless-Field-Oriented-Control-of-PMSM-for-Appliances-DS90003220A.pdf |

## Infineon
| File | Description | Source |
|---|---|---|
| infineon_6edl7141_product_brief.md | 6EDL7141 3-phase smart gate-driver product brief | https://www.infineon.com/assets/row/public/documents/corporate/events/infineon-6EDL7141-3-phase-smart-gate-drive-controller-ic-product-brief.pdf |
| infineon_imd70xa_gatedriver_datasheet.md | MOTIX IMD70xA 3-phase gate-driver datasheet | https://www.infineon.com/assets/row/public/documents/24/49/infineon-imd70xa-ds-en-datasheet-en.pdf |
| infineon_eval_6edl7141_usermanual.md | EVAL_6EDL7141 1kW 36V evaluation user manual | https://www.infineon.com/assets/row/public/documents/24/44/infineon-um043028-eval-6edl7141-1kw-36v-for-battery-powered-application-using-6edl7141-smart-gate-driver-usermanual-en.pdf |

## Analog Devices / Trinamic
| File | Description | Source |
|---|---|---|
| tmc2209_datasheet.md | TMC2209 stepper driver (StealthChop/SpreadCycle) | https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf |
| tmc6200_gatedriver_datasheet.md | TMC6200 3-phase BLDC/PMSM gate driver | https://www.analog.com/media/en/technical-documentation/data-sheets/TMC6200_datasheet_rev1.08.pdf |
| tmc4671_foc_servo_controller_datasheet.md | TMC4671 hardware FOC servo controller | https://www.analog.com/media/en/technical-documentation/data-sheets/TMC4671_datasheet_v1.06.pdf |

## Provided papers (in `sandbox/papers/`, for base queries E–H)
| File | Description |
|---|---|
| attention.md | "Attention Is All You Need" (Transformer) |
| cot.md | Chain-of-Thought Prompting |
| dpo.md | Direct Preference Optimization |
| lora.md | LoRA: Low-Rank Adaptation |
| react.md | ReAct: Reasoning + Acting |
