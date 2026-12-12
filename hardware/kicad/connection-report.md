# Kestrel Connection Report — Boards 5 and 8

> **IMPORTANT:** **Superseded in part, 2026-09-15.** This document describes board 5 built around a **Raspberry Pi Pico 2 module**. Decision-audit **item 4** was closed that day: board 5 now carries a **bare RP2350B, placed by the fab house**, for its 48 GPIO. Every Pico 2 part, footprint, pin number, and mounting detail below is historical; the RP2350's intended *signals* (SPI and UART to the CM5, the front-panel I²C bus, sequencer and protection lines) carry forward into the redraw, which is allocated against the RP2350B at work order step **B2**.

*Generated 2026-08-28 from the schematics' netlists — the same data the layout will be built from. This is the review artifact for connectivity: instead of tracing wires and labels by eye, read each net's row and judge whether those pins belong together. Regenerate after any schematic change. August 2026.*

**How to read it:** `U5(AP2553W6)·p3·EN @Power & Point-of-Load` means pin 3 of U5 (pin name EN) on that sheet. Everything in one row is one electrical node — the copper joins all of it. Power-symbol artifacts are omitted; GND is summarized.

## Board 5 — Compute Carrier

### Named nets — every connection, one row per net

Read each row and ask one question: *should these pins be joined?*

| Net | Connects (part · pin · pin name @ sheet) |
|---|---|
| **+13V8_DIG** | C1(2.2u 50V)·p1 @Power & Point-of-Load • C2(2.2u 50V)·p1 @Power & Point-of-Load • C21(2.2u 50V)·p1 @Power & Point-of-Load • C22(2.2u 50V)·p1 @Power & Point-of-Load • C23(100u 25V)·p1 @Power & Point-of-Load • C3(100u 25V)·p1 @Power & Point-of-Load • C91(2.2u 50V)·p1 @Power & Point-of-Load • C92(2.2u 50V)·p1 @Power & Point-of-Load • J50(Harness from board)·p1·Pin_1_1 @Power & Point-of-Load • R1(442k)·p1 @Power & Point-of-Load • R21(442k)·p1 @Power & Point-of-Load • R91(442k)·p1 @Power & Point-of-Load • U3(TPS54560BDDA)·p2·VIN_2 @Power & Point-of-Load • U4(TPS54560BDDA)·p2·VIN_2 @Power & Point-of-Load • U9(TPS54560BDDA)·p2·VIN_2 @Power & Point-of-Load |
| **+3V3** | C97(47u 10V)·p1 @Power & Point-of-Load • C98(47u 10V)·p1 @Power & Point-of-Load • L9(SRP1038CC-3R3M 3.3)·p2·2_2 @Power & Point-of-Load • R95(31.6k)·p1 @Power & Point-of-Load • U14(AP2553W6)·p1·IN_1 @Power & Point-of-Load • C102(100n)·p1 @Rear I/O • U23(SRV05-4)·p5·VCC_5 @Rear I/O • U24(SRV05-4)·p5·VCC_5 @Rear I/O • C55(100n)·p1 @Timing: GPS + RTC • J55(SparkFun NEO-M9N b)·p1·Pin_1_1 @Timing: GPS + RTC • U8(DS3231M)·p2·VCC_2 @Timing: GPS + RTC |
| **+3V3_CM5** | R55(1k)·p1 @CM5 Module • R56(1k)·p1 @CM5 Module • U7(CM5016064)·p78·GPIO_VREF(1.8v/3.3v_Input)_78 @CM5 Module • U7(CM5016064)·p84·+3.3v_(Output)_84 @CM5 Module • U7(CM5016064)·p86·+3.3v_(Output)_86 @CM5 Module • R62(240)·p1 @Rear I/O • R63(240)·p1 @Rear I/O |
| **+3V3_ISO** | J54(FFC to board 4 (sh)·p17·Pin_17_17 @Interface A (to Board 4) • J54(FFC to board 4 (sh)·p18·Pin_18_18 @Interface A (to Board 4) • C45(1u)·p1 @Power & Point-of-Load • U13(MCP1804T-3302I/OT)·p5·VOUT_5 @Power & Point-of-Load |
| **+3V3_M2** | U14(AP2553W6)·p6·OUT_6 @Power & Point-of-Load • J24(M.2 Socket M, 2280)·p2·3.3V_2 @Rear I/O • J24(M.2 Socket M, 2280)·p4·3.3V_4 @Rear I/O • J24(M.2 Socket M, 2280)·p12·3.3V_12 @Rear I/O • J24(M.2 Socket M, 2280)·p14·3.3V_14 @Rear I/O • J24(M.2 Socket M, 2280)·p16·3.3V_16 @Rear I/O • J24(M.2 Socket M, 2280)·p18·3.3V_18 @Rear I/O • J24(M.2 Socket M, 2280)·p70·3.3V_70 @Rear I/O • J24(M.2 Socket M, 2280)·p72·3.3V_72 @Rear I/O • J24(M.2 Socket M, 2280)·p74·3.3V_74 @Rear I/O |
| **+3V3_RP** | R50(10k)·p2 @Pico 2 / RP2350 Real-Time • R51(2.2k)·p1 @Pico 2 / RP2350 Real-Time • R52(2.2k)·p1 @Pico 2 / RP2350 Real-Time • U6(Raspberry Pi Pico )·p36·3V3_36 @Pico 2 / RP2350 Real-Time |
| **+5V_CM5** | U7(CM5016064)·p77·+5v_(Input)_77 @CM5 Module • U7(CM5016064)·p79·+5v_(Input)_79 @CM5 Module • U7(CM5016064)·p81·+5v_(Input)_81 @CM5 Module • U7(CM5016064)·p83·+5v_(Input)_83 @CM5 Module • U7(CM5016064)·p85·+5v_(Input)_85 @CM5 Module • U7(CM5016064)·p87·+5v_(Input)_87 @CM5 Module • C7(47u 10V)·p1 @Power & Point-of-Load • C8(47u 10V)·p1 @Power & Point-of-Load • C9(47u 10V)·p1 @Power & Point-of-Load • L3(SRP1038CC-3R3M 3.3)·p2·2_2 @Power & Point-of-Load • R5(53.6k)·p1 @Power & Point-of-Load |
| **+5V_PERIPH** | D50(SS14)·p2·A_2 @Pico 2 / RP2350 Real-Time • C27(47u 10V)·p1 @Power & Point-of-Load • C28(47u 10V)·p1 @Power & Point-of-Load • C29(47u 10V)·p1 @Power & Point-of-Load • C41(10u)·p1 @Power & Point-of-Load • C43(10u)·p1 @Power & Point-of-Load • L4(SRP1038CC-3R3M 3.3)·p2·2_2 @Power & Point-of-Load • R25(53.6k)·p1 @Power & Point-of-Load • T1(Wurth 750313638)·p2·PCT_2 @Power & Point-of-Load • U12(SN6505BDBVR)·p2·VCC_2 @Power & Point-of-Load • U12(SN6505BDBVR)·p5·EN_5 @Power & Point-of-Load • U5(AP2553W6)·p1·IN_1 @Power & Point-of-Load • F50(Polyfuse 500 mA)·p1 @Rear I/O • U20(SRV05-4)·p5·VCC_5 @Rear I/O • U21(SRV05-4)·p5·VCC_5 @Rear I/O |
| **+5V_USB_HOST** | C42(10u)·p1 @Power & Point-of-Load • U5(AP2553W6)·p6·OUT_6 @Power & Point-of-Load • J21(USB-C host, 1.5 A)·pA4·VBUS_A4 @Rear I/O • J21(USB-C host, 1.5 A)·pA9·VBUS_A9 @Rear I/O • J21(USB-C host, 1.5 A)·pB4·VBUS_B4 @Rear I/O • J21(USB-C host, 1.5 A)·pB9·VBUS_B9 @Rear I/O • R60(22k)·p1 @Rear I/O • R61(22k)·p1 @Rear I/O |
| **BCLK** | J54(FFC to board 4 (sh)·p2·Pin_2_2 @Interface A (to Board 4) |
| **CM5_HALTED_n** | U7(CM5016064)·p47·GPIO23_47 @CM5 Module • J50(Harness from board)·p5·Pin_5_5 @Power & Point-of-Load |
| **CM5_HALT_REQ** | U7(CM5016064)·p46·GPIO22_46 @CM5 Module • J50(Harness from board)·p4·Pin_4_4 @Power & Point-of-Load |
| **CM5_nRPIBOOT** | J51(Short to flash eMM)·p1·Pin_1_1 @CM5 Module • U7(CM5016064)·p93·nRPIBOOT_93 @CM5 Module |
| **CM5_PWR_BTN** | U7(CM5016064)·p92·PWR_BUT_92 @CM5 Module |
| **DATA_PTT** | J25(DATA mini-DIN-6)·p3 @Rear I/O |
| **DATA_RX_1200** | J25(DATA mini-DIN-6)·p5 @Rear I/O |
| **DATA_RX_9600** | J25(DATA mini-DIN-6)·p4 @Rear I/O |
| **DATA_SQL** | J25(DATA mini-DIN-6)·p6 @Rear I/O |
| **DATA_TX_AF** | J25(DATA mini-DIN-6)·p1 @Rear I/O |
| **DISP_BL_EN** | J52(FFC to board 6 (DS)·p20·Pin_20_20 @CM5 Module • U7(CM5016064)·p45·GPIO24_45 @CM5 Module |
| **DISP_SCL** | J52(FFC to board 6 (DS)·p18·Pin_18_18 @CM5 Module • U7(CM5016064)·p80·SCL0_80 @CM5 Module |
| **DISP_SDA** | J52(FFC to board 6 (DS)·p17·Pin_17_17 @CM5 Module • U7(CM5016064)·p82·SDA0_82 @CM5 Module |
| **DISP_TOUCH_INT** | J52(FFC to board 6 (DS)·p21·Pin_21_21 @CM5 Module • U7(CM5016064)·p24·GPIO26_24 @CM5 Module |
| **DSI_C_N** | J52(FFC to board 6 (DS)·p3·Pin_3_3 @CM5 Module • U7(CM5016064)·p127·MIPI0_C_N_127 @CM5 Module |
| **DSI_C_P** | J52(FFC to board 6 (DS)·p2·Pin_2_2 @CM5 Module • U7(CM5016064)·p129·MIPI0_C_P_129 @CM5 Module |
| **DSI_D0_N** | J52(FFC to board 6 (DS)·p6·Pin_6_6 @CM5 Module • U7(CM5016064)·p115·MIPI0_D0_N_115 @CM5 Module |
| **DSI_D0_P** | J52(FFC to board 6 (DS)·p5·Pin_5_5 @CM5 Module • U7(CM5016064)·p117·MIPI0_D0_P_117 @CM5 Module |
| **DSI_D1_N** | J52(FFC to board 6 (DS)·p9·Pin_9_9 @CM5 Module • U7(CM5016064)·p121·MIPI0_D1_N_121 @CM5 Module |
| **DSI_D1_P** | J52(FFC to board 6 (DS)·p8·Pin_8_8 @CM5 Module • U7(CM5016064)·p123·MIPI0_D1_P_123 @CM5 Module |
| **DSI_D2_N** | J52(FFC to board 6 (DS)·p12·Pin_12_12 @CM5 Module • U7(CM5016064)·p133·MIPI0_D2_N_133 @CM5 Module |
| **DSI_D2_P** | J52(FFC to board 6 (DS)·p11·Pin_11_11 @CM5 Module • U7(CM5016064)·p135·MIPI0_D2_P_135 @CM5 Module |
| **DSI_D3_N** | J52(FFC to board 6 (DS)·p15·Pin_15_15 @CM5 Module • U7(CM5016064)·p139·MIPI0_D3_N_139 @CM5 Module |
| **DSI_D3_P** | J52(FFC to board 6 (DS)·p14·Pin_14_14 @CM5 Module • U7(CM5016064)·p141·MIPI0_D3_P_141 @CM5 Module |
| **ETH_CT** | C70(100n 250V (Bob Smi)·p1 @Rear I/O • J22(MagJack A70-112-33)·p4·CT_4 @Rear I/O • J22(MagJack A70-112-33)·p5·CT_5 @Rear I/O |
| **ETH_LEDG_A** | J22(MagJack A70-112-33)·p17·LEDG_A_17 @Rear I/O • R63(240)·p2 @Rear I/O |
| **ETH_LEDG_K** | U7(CM5016064)·p17·Ethernet_nLED2(3.3v)_17 @CM5 Module • J22(MagJack A70-112-33)·p18·LEDG_K_18 @Rear I/O |
| **ETH_LEDY_A** | J22(MagJack A70-112-33)·p15·LEDY_A_15 @Rear I/O • R62(240)·p2 @Rear I/O |
| **ETH_LEDY_K** | U7(CM5016064)·p15·Ethernet_nLED3(3.3v)_15 @CM5 Module • J22(MagJack A70-112-33)·p16·LEDY_K_16 @Rear I/O |
| **ETH_MDI0_N** | U7(CM5016064)·p10·Ethernet_Pair0_N_10 @CM5 Module • J22(MagJack A70-112-33)·p2·TRD0-_2 @Rear I/O • U23(SRV05-4)·p3·IO2_3 @Rear I/O |
| **ETH_MDI0_P** | U7(CM5016064)·p12·Ethernet_Pair0_P_12 @CM5 Module • J22(MagJack A70-112-33)·p1·TRD0+_1 @Rear I/O • U23(SRV05-4)·p1·IO1_1 @Rear I/O |
| **ETH_MDI1_N** | U7(CM5016064)·p6·Ethernet_Pair1_N_6 @CM5 Module • J22(MagJack A70-112-33)·p6·TRD1-_6 @Rear I/O • U23(SRV05-4)·p6·IO4_6 @Rear I/O |
| **ETH_MDI1_P** | U7(CM5016064)·p4·Ethernet_Pair1_P_4 @CM5 Module • J22(MagJack A70-112-33)·p3·TRD1+_3 @Rear I/O • U23(SRV05-4)·p4·IO3_4 @Rear I/O |
| **ETH_MDI2_N** | U7(CM5016064)·p9·Ethernet_Pair2_N_9 @CM5 Module • J22(MagJack A70-112-33)·p8·TRD2-_8 @Rear I/O • U24(SRV05-4)·p3·IO2_3 @Rear I/O |
| **ETH_MDI2_P** | U7(CM5016064)·p11·Ethernet_Pair2_P_11 @CM5 Module • J22(MagJack A70-112-33)·p7·TRD2+_7 @Rear I/O • U24(SRV05-4)·p1·IO1_1 @Rear I/O |
| **ETH_MDI3_N** | U7(CM5016064)·p5·Ethernet_Pair3_N_5 @CM5 Module • J22(MagJack A70-112-33)·p10·TRD3-_10 @Rear I/O • U24(SRV05-4)·p6·IO4_6 @Rear I/O |
| **ETH_MDI3_P** | U7(CM5016064)·p3·Ethernet_Pair3_P_3 @CM5 Module • J22(MagJack A70-112-33)·p9·TRD3+_9 @Rear I/O • U24(SRV05-4)·p4·IO3_4 @Rear I/O |
| **FP_SCL** | J53(Front-panel I2C tr)·p2·Pin_2_2 @Pico 2 / RP2350 Real-Time • R52(2.2k)·p2 @Pico 2 / RP2350 Real-Time • U6(Raspberry Pi Pico )·p7·GP5_7 @Pico 2 / RP2350 Real-Time |
| **FP_SDA** | J53(Front-panel I2C tr)·p1·Pin_1_1 @Pico 2 / RP2350 Real-Time • R51(2.2k)·p2 @Pico 2 / RP2350 Real-Time • U6(Raspberry Pi Pico )·p6·GP4_6 @Pico 2 / RP2350 Real-Time |
| **FSYNC** | J54(FFC to board 4 (sh)·p4·Pin_4_4 @Interface A (to Board 4) |
| GND | *(the ground net — 188 pins, not listed)* |
| **GND_ISO** | J54(FFC to board 4 (sh)·p19·Pin_19_19 @Interface A (to Board 4) • J54(FFC to board 4 (sh)·p22·Pin_22_22 @Interface A (to Board 4) • C44(10u)·p2 @Power & Point-of-Load • C45(1u)·p2 @Power & Point-of-Load • T1(Wurth 750313638)·p5·SCT_5 @Power & Point-of-Load • U13(MCP1804T-3302I/OT)·p2·GND_2 @Power & Point-of-Load |
| **GPS_PPS** | U7(CM5016064)·p49·GPIO18_49 @CM5 Module • J55(SparkFun NEO-M9N b)·p5·Pin_5_5 @Timing: GPS + RTC |
| **GPS_RX** | U7(CM5016064)·p54·GPIO4_54 @CM5 Module • J55(SparkFun NEO-M9N b)·p4·Pin_4_4 @Timing: GPS + RTC |
| **GPS_TX** | U7(CM5016064)·p34·GPIO5_34 @CM5 Module • J55(SparkFun NEO-M9N b)·p3·Pin_3_3 @Timing: GPS + RTC |
| **HDMI0_CEC** | U7(CM5016064)·p151·HDMI0_CEC_151 @CM5 Module • J23(HDMI type A)·p13·CEC_13 @Rear I/O • U22(SRV05-4)·p4·IO3_4 @Rear I/O |
| **HDMI0_CLK_N** | U7(CM5016064)·p190·HDMI0_CLK_N_190 @CM5 Module • J23(HDMI type A)·p12·CK-_12 @Rear I/O |
| **HDMI0_CLK_P** | U7(CM5016064)·p188·HDMI0_CLK_P_188 @CM5 Module • J23(HDMI type A)·p10·CK+_10 @Rear I/O |
| **HDMI0_HPD** | U7(CM5016064)·p153·HDMI0_HOTPLUG_153 @CM5 Module • J23(HDMI type A)·p19·HPD/HEAC-_19 @Rear I/O • U22(SRV05-4)·p6·IO4_6 @Rear I/O |
| **HDMI0_SCL** | U7(CM5016064)·p200·HDMI0_SCL_200 @CM5 Module • J23(HDMI type A)·p15·SCL_15 @Rear I/O • U22(SRV05-4)·p1·IO1_1 @Rear I/O |
| **HDMI0_SDA** | U7(CM5016064)·p199·HDMI0_SDA_199 @CM5 Module • J23(HDMI type A)·p16·SDA_16 @Rear I/O • U22(SRV05-4)·p3·IO2_3 @Rear I/O |
| **HDMI0_TX0_N** | U7(CM5016064)·p184·HDMI0_TX0_N_184 @CM5 Module • J23(HDMI type A)·p9·D0-_9 @Rear I/O |
| **HDMI0_TX0_P** | U7(CM5016064)·p182·HDMI0_TX0_P_182 @CM5 Module • J23(HDMI type A)·p7·D0+_7 @Rear I/O |
| **HDMI0_TX1_N** | U7(CM5016064)·p178·HDMI0_TX1_N_178 @CM5 Module • J23(HDMI type A)·p6·D1-_6 @Rear I/O |
| **HDMI0_TX1_P** | U7(CM5016064)·p176·HDMI0_TX1_P_176 @CM5 Module • J23(HDMI type A)·p4·D1+_4 @Rear I/O |
| **HDMI0_TX2_N** | U7(CM5016064)·p172·HDMI0_TX2_N_172 @CM5 Module • J23(HDMI type A)·p3·D2-_3 @Rear I/O |
| **HDMI0_TX2_P** | U7(CM5016064)·p170·HDMI0_TX2_P_170 @CM5 Module • J23(HDMI type A)·p1·D2+_1 @Rear I/O |
| **HDMI_5V** | C101(100n)·p1 @Rear I/O • F50(Polyfuse 500 mA)·p2 @Rear I/O • J23(HDMI type A)·p18·+5V_18 @Rear I/O • U22(SRV05-4)·p5·VCC_5 @Rear I/O |
| **HOST_CC1** | J21(USB-C host, 1.5 A)·pA5·CC1_A5 @Rear I/O • R60(22k)·p2 @Rear I/O • U21(SRV05-4)·p4·IO3_4 @Rear I/O |
| **HOST_CC2** | J21(USB-C host, 1.5 A)·pB5·CC2_B5 @Rear I/O • R61(22k)·p2 @Rear I/O • U21(SRV05-4)·p6·IO4_6 @Rear I/O |
| **I2C1_SCL** | U7(CM5016064)·p56·GPIO3_56 @CM5 Module • J50(Harness from board)·p8·Pin_8_8 @Power & Point-of-Load • U8(DS3231M)·p16·SCL_16 @Timing: GPS + RTC |
| **I2C1_SDA** | U7(CM5016064)·p58·GPIO2_58 @CM5 Module • J50(Harness from board)·p7·Pin_7_7 @Power & Point-of-Load • U8(DS3231M)·p15·SDA_15 @Timing: GPS + RTC |
| **LED_nACT** | D55(LED)·p1·K_1 @CM5 Module • U7(CM5016064)·p21·LED_nACT_21 @CM5 Module |
| **LED_nPWR** | D56(LED)·p1·K_1 @CM5 Module • U7(CM5016064)·p95·LED_nPWR_95 @CM5 Module |
| **M2_PWR_EN** | U7(CM5016064)·p106·PCIE_PWR_EN_106 @CM5 Module • U14(AP2553W6)·p3·EN_3 @Power & Point-of-Load |
| **PCIe_CLK_N** | U7(CM5016064)·p112·PCIe_CLK_N_112 @CM5 Module • J24(M.2 Socket M, 2280)·p53·REFCLKn_53 @Rear I/O |
| **PCIe_CLK_P** | U7(CM5016064)·p110·PCIe_CLK_P_110 @CM5 Module • J24(M.2 Socket M, 2280)·p55·REFCLKp_55 @Rear I/O |
| **PCIe_nCLKREQ** | U7(CM5016064)·p102·PCIe_nCLKREQ_102 @CM5 Module • J24(M.2 Socket M, 2280)·p52·~{CLKREQ}_52 @Rear I/O |
| **PCIe_nRST** | U7(CM5016064)·p109·PCIe_nRST_109 @CM5 Module • J24(M.2 Socket M, 2280)·p50·~{PERST}_50 @Rear I/O |
| **PCIe_nWAKE** | U7(CM5016064)·p104·PCIE_nWAKE_104 @CM5 Module • J24(M.2 Socket M, 2280)·p54·~{PEWAKE}_54 @Rear I/O |
| **PCIe_RX_N** | U7(CM5016064)·p118·PCIe_RX_N_118 @CM5 Module • J24(M.2 Socket M, 2280)·p41·PETn0_41 @Rear I/O |
| **PCIe_RX_P** | U7(CM5016064)·p116·PCIe_RX_P_116 @CM5 Module • J24(M.2 Socket M, 2280)·p43·PETp0_43 @Rear I/O |
| **PCIe_TX_N** | U7(CM5016064)·p124·PCIe_TX_N_124 @CM5 Module • J24(M.2 Socket M, 2280)·p47·PERn0_47 @Rear I/O |
| **PCIe_TX_P** | U7(CM5016064)·p122·PCIe_TX_P_122 @CM5 Module • J24(M.2 Socket M, 2280)·p49·PERp0_49 @Rear I/O |
| **Power & Point-of-Load/CP3** | C5(22p)·p1 @Power & Point-of-Load • R3(16.2k)·p1 @Power & Point-of-Load • U3(TPS54560BDDA)·p6·COMP_6 @Power & Point-of-Load |
| **Power & Point-of-Load/CP4** | C25(22p)·p1 @Power & Point-of-Load • R23(16.2k)·p1 @Power & Point-of-Load • U4(TPS54560BDDA)·p6·COMP_6 @Power & Point-of-Load |
| **Power & Point-of-Load/CP9** | C95(33p)·p1 @Power & Point-of-Load • R93(10.7k)·p1 @Power & Point-of-Load • U9(TPS54560BDDA)·p6·COMP_6 @Power & Point-of-Load |
| **Rear I{slash}O/AMP_KEY_TIP** | J26(AMP KEY (RCA))·p1·In_1 @Rear I/O • Q50(2N7002 (see note))·p3·D_3 @Rear I/O |
| **RESET_n** | J54(FFC to board 4 (sh)·p12·Pin_12_12 @Interface A (to Board 4) |
| **RP2350_NOTIFY** | U6(Raspberry Pi Pico )·p27·GP21_27 @Pico 2 / RP2350 Real-Time • J50(Harness from board)·p6·Pin_6_6 @Power & Point-of-Load |
| **RP_AMP_KEY** | Q50(2N7002 (see note))·p1·G_1 @Rear I/O • R64(100k)·p1 @Rear I/O |
| **RP_RUN** | U7(CM5016064)·p48·GPIO27_48 @CM5 Module • R50(10k)·p1 @Pico 2 / RP2350 Real-Time • U6(Raspberry Pi Pico )·p30·RUN_30 @Pico 2 / RP2350 Real-Time |
| **SCL_ISO** | J54(FFC to board 4 (sh)·p15·Pin_15_15 @Interface A (to Board 4) |
| **SDA_ISO** | J54(FFC to board 4 (sh)·p14·Pin_14_14 @Interface A (to Board 4) |
| **SD_RX** | J54(FFC to board 4 (sh)·p6·Pin_6_6 @Interface A (to Board 4) |
| **SD_RX2** | J54(FFC to board 4 (sh)·p8·Pin_8_8 @Interface A (to Board 4) |
| **SD_TX** | J54(FFC to board 4 (sh)·p10·Pin_10_10 @Interface A (to Board 4) |
| **SPI_CE0** | U7(CM5016064)·p39·GPIO8_39 @CM5 Module • U6(Raspberry Pi Pico )·p22·GP17_22 @Pico 2 / RP2350 Real-Time |
| **SPI_DRDY** | U7(CM5016064)·p41·GPIO25_41 @CM5 Module • U6(Raspberry Pi Pico )·p26·GP20_26 @Pico 2 / RP2350 Real-Time |
| **SPI_MISO** | U7(CM5016064)·p40·GPIO9_40 @CM5 Module • U6(Raspberry Pi Pico )·p25·GP19_25 @Pico 2 / RP2350 Real-Time |
| **SPI_MOSI** | U7(CM5016064)·p44·GPIO10_44 @CM5 Module • U6(Raspberry Pi Pico )·p21·GP16_21 @Pico 2 / RP2350 Real-Time |
| **SPI_SCLK** | U7(CM5016064)·p38·GPIO11_38 @CM5 Module • U6(Raspberry Pi Pico )·p24·GP18_24 @Pico 2 / RP2350 Real-Time |
| **UART_RP_RX** | U7(CM5016064)·p55·GPIO14_55 @CM5 Module • U6(Raspberry Pi Pico )·p2·GP1_2 @Pico 2 / RP2350 Real-Time |
| **UART_RP_TX** | U7(CM5016064)·p51·GPIO15_51 @CM5 Module • U6(Raspberry Pi Pico )·p1·GP0_1 @Pico 2 / RP2350 Real-Time |
| **unconnected-(J20-SBU1-PadA8)** | J20(USB-C gadget (CAT))·pA8·SBU1_A8 @Rear I/O |
| **unconnected-(J20-SBU2-PadB8)** | J20(USB-C gadget (CAT))·pB8·SBU2_B8 @Rear I/O |
| **unconnected-(J21-SBU1-PadA8)** | J21(USB-C host, 1.5 A)·pA8·SBU1_A8 @Rear I/O |
| **unconnected-(J21-SBU2-PadB8)** | J21(USB-C host, 1.5 A)·pB8·SBU2_B8 @Rear I/O |
| **unconnected-(J22-VC1-Pad11)** | J22(MagJack A70-112-33)·p11·VC1_11 @Rear I/O |
| **unconnected-(J22-VC2-Pad12)** | J22(MagJack A70-112-33)·p12·VC2_12 @Rear I/O |
| **unconnected-(J22-VC3-Pad13)** | J22(MagJack A70-112-33)·p13·VC3_13 @Rear I/O |
| **unconnected-(J22-VC4-Pad14)** | J22(MagJack A70-112-33)·p14·VC4_14 @Rear I/O |
| **unconnected-(J23-CKS-Pad11)** | J23(HDMI type A)·p11·CKS_11 @Rear I/O |
| **unconnected-(J23-D0S-Pad8)** | J23(HDMI type A)·p8·D0S_8 @Rear I/O |
| **unconnected-(J23-D1S-Pad5)** | J23(HDMI type A)·p5·D1S_5 @Rear I/O |
| **unconnected-(J23-D2S-Pad2)** | J23(HDMI type A)·p2·D2S_2 @Rear I/O |
| **unconnected-(J23-UTILITY{slash}HEAC+-Pad14)** | J23(HDMI type A)·p14·UTILITY/HEAC+_14 @Rear I/O |
| **unconnected-(J24-DAS{slash}~{DSS}{slash}~{LED1}-Pad10)** | J24(M.2 Socket M, 2280)·p10·DAS/~{DSS}/~{LED1}_10 @Rear I/O |
| **unconnected-(J24-DEVSLP-Pad38)** | J24(M.2 Socket M, 2280)·p38·DEVSLP_38 @Rear I/O |
| **unconnected-(J24-NC-Pad20)** | J24(M.2 Socket M, 2280)·p20·NC_20 @Rear I/O |
| **unconnected-(J24-NC-Pad22)** | J24(M.2 Socket M, 2280)·p22·NC_22 @Rear I/O |
| **unconnected-(J24-NC-Pad24)** | J24(M.2 Socket M, 2280)·p24·NC_24 @Rear I/O |
| **unconnected-(J24-NC-Pad26)** | J24(M.2 Socket M, 2280)·p26·NC_26 @Rear I/O |
| **unconnected-(J24-NC-Pad28)** | J24(M.2 Socket M, 2280)·p28·NC_28 @Rear I/O |
| **unconnected-(J24-NC-Pad30)** | J24(M.2 Socket M, 2280)·p30·NC_30 @Rear I/O |
| **unconnected-(J24-NC-Pad32)** | J24(M.2 Socket M, 2280)·p32·NC_32 @Rear I/O |
| **unconnected-(J24-NC-Pad34)** | J24(M.2 Socket M, 2280)·p34·NC_34 @Rear I/O |
| **unconnected-(J24-NC-Pad36)** | J24(M.2 Socket M, 2280)·p36·NC_36 @Rear I/O |
| **unconnected-(J24-NC-Pad40)** | J24(M.2 Socket M, 2280)·p40·NC_40 @Rear I/O |
| **unconnected-(J24-NC-Pad42)** | J24(M.2 Socket M, 2280)·p42·NC_42 @Rear I/O |
| **unconnected-(J24-NC-Pad44)** | J24(M.2 Socket M, 2280)·p44·NC_44 @Rear I/O |
| **unconnected-(J24-NC-Pad46)** | J24(M.2 Socket M, 2280)·p46·NC_46 @Rear I/O |
| **unconnected-(J24-NC-Pad48)** | J24(M.2 Socket M, 2280)·p48·NC_48 @Rear I/O |
| **unconnected-(J24-NC-Pad56)** | J24(M.2 Socket M, 2280)·p56·NC_56 @Rear I/O |
| **unconnected-(J24-NC-Pad58)** | J24(M.2 Socket M, 2280)·p58·NC_58 @Rear I/O |
| **unconnected-(J24-NC-Pad6)** | J24(M.2 Socket M, 2280)·p6·NC_6 @Rear I/O |
| **unconnected-(J24-NC-Pad67)** | J24(M.2 Socket M, 2280)·p67·NC_67 @Rear I/O |
| **unconnected-(J24-NC-Pad8)** | J24(M.2 Socket M, 2280)·p8·NC_8 @Rear I/O |
| **unconnected-(J24-PadS1)** | J24(M.2 Socket M, 2280)·pS1·S1_S1 @Rear I/O |
| **unconnected-(J24-PadS2)** | J24(M.2 Socket M, 2280)·pS2·S2_S2 @Rear I/O |
| **unconnected-(J24-PEDET-Pad69)** | J24(M.2 Socket M, 2280)·p69·PEDET_69 @Rear I/O |
| **unconnected-(J24-PERn1-Pad35)** | J24(M.2 Socket M, 2280)·p35·PERn1_35 @Rear I/O |
| **unconnected-(J24-PERn2-Pad23)** | J24(M.2 Socket M, 2280)·p23·PERn2_23 @Rear I/O |
| **unconnected-(J24-PERn3-Pad11)** | J24(M.2 Socket M, 2280)·p11·PERn3_11 @Rear I/O |
| **unconnected-(J24-PERp1-Pad37)** | J24(M.2 Socket M, 2280)·p37·PERp1_37 @Rear I/O |
| **unconnected-(J24-PERp2-Pad25)** | J24(M.2 Socket M, 2280)·p25·PERp2_25 @Rear I/O |
| **unconnected-(J24-PERp3-Pad13)** | J24(M.2 Socket M, 2280)·p13·PERp3_13 @Rear I/O |
| **unconnected-(J24-PETn1-Pad29)** | J24(M.2 Socket M, 2280)·p29·PETn1_29 @Rear I/O |
| **unconnected-(J24-PETn2-Pad17)** | J24(M.2 Socket M, 2280)·p17·PETn2_17 @Rear I/O |
| **unconnected-(J24-PETn3-Pad5)** | J24(M.2 Socket M, 2280)·p5·PETn3_5 @Rear I/O |
| **unconnected-(J24-PETp1-Pad31)** | J24(M.2 Socket M, 2280)·p31·PETp1_31 @Rear I/O |
| **unconnected-(J24-PETp2-Pad19)** | J24(M.2 Socket M, 2280)·p19·PETp2_19 @Rear I/O |
| **unconnected-(J24-PETp3-Pad7)** | J24(M.2 Socket M, 2280)·p7·PETp3_7 @Rear I/O |
| **unconnected-(J24-SUSCLK-Pad68)** | J24(M.2 Socket M, 2280)·p68·SUSCLK_68 @Rear I/O |
| **unconnected-(J54-Pin_20-Pad20)** | J54(FFC to board 4 (sh)·p20·Pin_20_20 @Interface A (to Board 4) |
| **unconnected-(J54-Pin_21-Pad21)** | J54(FFC to board 4 (sh)·p21·Pin_21_21 @Interface A (to Board 4) |
| **unconnected-(J55-Pin_6-Pad6)** | J55(SparkFun NEO-M9N b)·p6·Pin_6_6 @Timing: GPS + RTC |
| **unconnected-(U13-NC-Pad3)** | U13(MCP1804T-3302I/OT)·p3·NC_3 @Power & Point-of-Load |
| **unconnected-(U14-nFault-Pad4)** | U14(AP2553W6)·p4·nFault_4 @Power & Point-of-Load |
| **unconnected-(U5-nFault-Pad4)** | U5(AP2553W6)·p4·nFault_4 @Power & Point-of-Load |
| **unconnected-(U6-3V3_EN-Pad37)** | U6(Raspberry Pi Pico )·p37·3V3_EN_37 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-ADC_VREF-Pad35)** | U6(Raspberry Pi Pico )·p35·ADC_VREF_35 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP10-Pad14)** | U6(Raspberry Pi Pico )·p14·GP10_14 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP11-Pad15)** | U6(Raspberry Pi Pico )·p15·GP11_15 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP12-Pad16)** | U6(Raspberry Pi Pico )·p16·GP12_16 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP13-Pad17)** | U6(Raspberry Pi Pico )·p17·GP13_17 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP14-Pad19)** | U6(Raspberry Pi Pico )·p19·GP14_19 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP15-Pad20)** | U6(Raspberry Pi Pico )·p20·GP15_20 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP2-Pad4)** | U6(Raspberry Pi Pico )·p4·GP2_4 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP22-Pad29)** | U6(Raspberry Pi Pico )·p29·GP22_29 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP26_A0-Pad31)** | U6(Raspberry Pi Pico )·p31·GP26_A0_31 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP27_A1-Pad32)** | U6(Raspberry Pi Pico )·p32·GP27_A1_32 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP28_A2-Pad34)** | U6(Raspberry Pi Pico )·p34·GP28_A2_34 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP3-Pad5)** | U6(Raspberry Pi Pico )·p5·GP3_5 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP6-Pad9)** | U6(Raspberry Pi Pico )·p9·GP6_9 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP7-Pad10)** | U6(Raspberry Pi Pico )·p10·GP7_10 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP8-Pad11)** | U6(Raspberry Pi Pico )·p11·GP8_11 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-GP9-Pad12)** | U6(Raspberry Pi Pico )·p12·GP9_12 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U6-VBUS-Pad40)** | U6(Raspberry Pi Pico )·p40·VBUS_40 @Pico 2 / RP2350 Real-Time |
| **unconnected-(U7A-+1.8v_(Output)-Pad88)** | U7(CM5016064)·p88·+1.8v_(Output)_88 @CM5 Module |
| **unconnected-(U7A-+1.8v_(Output)-Pad90)** | U7(CM5016064)·p90·+1.8v_(Output)_90 @CM5 Module |
| **unconnected-(U7A-BT_nDisable-Pad91)** | U7(CM5016064)·p91·BT_nDisable_91 @CM5 Module |
| **unconnected-(U7A-CAM_GPIO0-Pad97)** | U7(CM5016064)·p97·CAM_GPIO0_97 @CM5 Module |
| **unconnected-(U7A-CAM_GPIO1-Pad100)** | U7(CM5016064)·p100·CAM_GPIO1_100 @CM5 Module |
| **unconnected-(U7A-EEPROM_nWP-Pad20)** | U7(CM5016064)·p20·EEPROM_nWP_20 @CM5 Module |
| **unconnected-(U7A-Ethernet_SYNC_OUT(3.3v)-Pad18)** | U7(CM5016064)·p18·Ethernet_SYNC_OUT(3.3v)_18 @CM5 Module |
| **unconnected-(U7A-FAN_PWM-Pad19)** | U7(CM5016064)·p19·FAN_PWM_19 @CM5 Module |
| **unconnected-(U7A-FAN_TACHO-Pad16)** | U7(CM5016064)·p16·FAN_TACHO_16 @CM5 Module |
| **unconnected-(U7A-GPIO12-Pad31)** | U7(CM5016064)·p31·GPIO12_31 @CM5 Module |
| **unconnected-(U7A-GPIO13-Pad28)** | U7(CM5016064)·p28·GPIO13_28 @CM5 Module |
| **unconnected-(U7A-GPIO16-Pad29)** | U7(CM5016064)·p29·GPIO16_29 @CM5 Module |
| **unconnected-(U7A-GPIO19-Pad26)** | U7(CM5016064)·p26·GPIO19_26 @CM5 Module |
| **unconnected-(U7A-GPIO20-Pad27)** | U7(CM5016064)·p27·GPIO20_27 @CM5 Module |
| **unconnected-(U7A-GPIO21-Pad25)** | U7(CM5016064)·p25·GPIO21_25 @CM5 Module |
| **unconnected-(U7A-GPIO6-Pad30)** | U7(CM5016064)·p30·GPIO6_30 @CM5 Module |
| **unconnected-(U7A-GPIO7-Pad37)** | U7(CM5016064)·p37·GPIO7_37 @CM5 Module |
| **unconnected-(U7A-ID_SC-Pad35)** | U7(CM5016064)·p35·ID_SC_35 @CM5 Module |
| **unconnected-(U7A-ID_SD-Pad36)** | U7(CM5016064)·p36·ID_SD_36 @CM5 Module |
| **unconnected-(U7A-PMIC_ENABLE-Pad99)** | U7(CM5016064)·p99·PMIC_ENABLE_99 @CM5 Module |
| **unconnected-(U7A-SD_CLK-Pad57)** | U7(CM5016064)·p57·SD_CLK_57 @CM5 Module |
| **unconnected-(U7A-SD_CMD-Pad62)** | U7(CM5016064)·p62·SD_CMD_62 @CM5 Module |
| **unconnected-(U7A-SD_DAT0-Pad63)** | U7(CM5016064)·p63·SD_DAT0_63 @CM5 Module |
| **unconnected-(U7A-SD_DAT1-Pad67)** | U7(CM5016064)·p67·SD_DAT1_67 @CM5 Module |
| **unconnected-(U7A-SD_DAT2-Pad69)** | U7(CM5016064)·p69·SD_DAT2_69 @CM5 Module |
| **unconnected-(U7A-SD_DAT3-Pad61)** | U7(CM5016064)·p61·SD_DAT3_61 @CM5 Module |
| **unconnected-(U7A-SD_DAT4-Pad68)** | U7(CM5016064)·p68·SD_DAT4_68 @CM5 Module |
| **unconnected-(U7A-SD_DAT5-Pad64)** | U7(CM5016064)·p64·SD_DAT5_64 @CM5 Module |
| **unconnected-(U7A-SD_DAT6-Pad72)** | U7(CM5016064)·p72·SD_DAT6_72 @CM5 Module |
| **unconnected-(U7A-SD_DAT7-Pad70)** | U7(CM5016064)·p70·SD_DAT7_70 @CM5 Module |
| **unconnected-(U7A-SD_PWR_ON-Pad75)** | U7(CM5016064)·p75·SD_PWR_ON_75 @CM5 Module |
| **unconnected-(U7A-SD_VDD_Override-Pad73)** | U7(CM5016064)·p73·SD_VDD_Override_73 @CM5 Module |
| **unconnected-(U7A-VBAT-Pad76)** | U7(CM5016064)·p76·VBAT_76 @CM5 Module |
| **unconnected-(U7A-WiFi_nDisable-Pad89)** | U7(CM5016064)·p89·WiFi_nDisable_89 @CM5 Module |
| **unconnected-(U7B-HDMI1_CEC-Pad149)** | U7(CM5016064)·p149·HDMI1_CEC_149 @CM5 Module |
| **unconnected-(U7B-HDMI1_CLK_N-Pad166)** | U7(CM5016064)·p166·HDMI1_CLK_N_166 @CM5 Module |
| **unconnected-(U7B-HDMI1_CLK_P-Pad164)** | U7(CM5016064)·p164·HDMI1_CLK_P_164 @CM5 Module |
| **unconnected-(U7B-HDMI1_HOTPLUG-Pad143)** | U7(CM5016064)·p143·HDMI1_HOTPLUG_143 @CM5 Module |
| **unconnected-(U7B-HDMI1_SCL-Pad147)** | U7(CM5016064)·p147·HDMI1_SCL_147 @CM5 Module |
| **unconnected-(U7B-HDMI1_SDA-Pad145)** | U7(CM5016064)·p145·HDMI1_SDA_145 @CM5 Module |
| **unconnected-(U7B-HDMI1_TX0_N-Pad160)** | U7(CM5016064)·p160·HDMI1_TX0_N_160 @CM5 Module |
| **unconnected-(U7B-HDMI1_TX0_P-Pad158)** | U7(CM5016064)·p158·HDMI1_TX0_P_158 @CM5 Module |
| **unconnected-(U7B-HDMI1_TX1_N-Pad154)** | U7(CM5016064)·p154·HDMI1_TX1_N_154 @CM5 Module |
| **unconnected-(U7B-HDMI1_TX1_P-Pad152)** | U7(CM5016064)·p152·HDMI1_TX1_P_152 @CM5 Module |
| **unconnected-(U7B-HDMI1_TX2_N-Pad148)** | U7(CM5016064)·p148·HDMI1_TX2_N_148 @CM5 Module |
| **unconnected-(U7B-HDMI1_TX2_P-Pad146)** | U7(CM5016064)·p146·HDMI1_TX2_P_146 @CM5 Module |
| **unconnected-(U7B-MIPI1_C_N-Pad187)** | U7(CM5016064)·p187·MIPI1_C_N_187 @CM5 Module |
| **unconnected-(U7B-MIPI1_C_P-Pad189)** | U7(CM5016064)·p189·MIPI1_C_P_189 @CM5 Module |
| **unconnected-(U7B-MIPI1_D0_N-Pad175)** | U7(CM5016064)·p175·MIPI1_D0_N_175 @CM5 Module |
| **unconnected-(U7B-MIPI1_D0_P-Pad177)** | U7(CM5016064)·p177·MIPI1_D0_P_177 @CM5 Module |
| **unconnected-(U7B-MIPI1_D1_N-Pad181)** | U7(CM5016064)·p181·MIPI1_D1_N_181 @CM5 Module |
| **unconnected-(U7B-MIPI1_D1_P-Pad183)** | U7(CM5016064)·p183·MIPI1_D1_P_183 @CM5 Module |
| **unconnected-(U7B-MIPI1_D2_N-Pad193)** | U7(CM5016064)·p193·MIPI1_D2_N_193 @CM5 Module |
| **unconnected-(U7B-MIPI1_D2_P-Pad195)** | U7(CM5016064)·p195·MIPI1_D2_P_195 @CM5 Module |
| **unconnected-(U7B-MIPI1_D3_N-Pad194)** | U7(CM5016064)·p194·MIPI1_D3_N_194 @CM5 Module |
| **unconnected-(U7B-MIPI1_D3_P-Pad196)** | U7(CM5016064)·p196·MIPI1_D3_P_196 @CM5 Module |
| **unconnected-(U7B-USB3-0-RX_N-Pad128)** | U7(CM5016064)·p128·USB3-0-RX_N_128 @CM5 Module |
| **unconnected-(U7B-USB3-0-RX_P-Pad130)** | U7(CM5016064)·p130·USB3-0-RX_P_130 @CM5 Module |
| **unconnected-(U7B-USB3-0-TX_N-Pad140)** | U7(CM5016064)·p140·USB3-0-TX_N_140 @CM5 Module |
| **unconnected-(U7B-USB3-0-TX_P-Pad142)** | U7(CM5016064)·p142·USB3-0-TX_P_142 @CM5 Module |
| **unconnected-(U7B-USB3-1-D_N-Pad165)** | U7(CM5016064)·p165·USB3-1-D_N_165 @CM5 Module |
| **unconnected-(U7B-USB3-1-D_P-Pad163)** | U7(CM5016064)·p163·USB3-1-D_P_163 @CM5 Module |
| **unconnected-(U7B-USB3-1-RX_N-Pad157)** | U7(CM5016064)·p157·USB3-1-RX_N_157 @CM5 Module |
| **unconnected-(U7B-USB3-1-RX_P-Pad159)** | U7(CM5016064)·p159·USB3-1-RX_P_159 @CM5 Module |
| **unconnected-(U7B-USB3-1-TX_N-Pad169)** | U7(CM5016064)·p169·USB3-1-TX_N_169 @CM5 Module |
| **unconnected-(U7B-USB3-1-TX_P-Pad171)** | U7(CM5016064)·p171·USB3-1-TX_P_171 @CM5 Module |
| **unconnected-(U7B-USB_OTG_ID-Pad101)** | U7(CM5016064)·p101·USB_OTG_ID_101 @CM5 Module |
| **unconnected-(U7B-VBUS_EN-Pad111)** | U7(CM5016064)·p111·VBUS_EN_111 @CM5 Module |
| **unconnected-(U8-32KHZ-Pad1)** | U8(DS3231M)·p1·32KHZ_1 @Timing: GPS + RTC |
| **unconnected-(U8-~{INT}{slash}SQW-Pad3)** | U8(DS3231M)·p3·~{INT}/SQW_3 @Timing: GPS + RTC |
| **unconnected-(U8-~{RST}-Pad4)** | U8(DS3231M)·p4·~{RST}_4 @Timing: GPS + RTC |
| **USB_CC1** | U7(CM5016064)·p94·CC1_94 @CM5 Module • J20(USB-C gadget (CAT))·pA5·CC1_A5 @Rear I/O • U20(SRV05-4)·p4·IO3_4 @Rear I/O |
| **USB_CC2** | U7(CM5016064)·p96·CC2_96 @CM5 Module • J20(USB-C gadget (CAT))·pB5·CC2_B5 @Rear I/O • U20(SRV05-4)·p6·IO4_6 @Rear I/O |
| **USB_GADGET_VBUS** | J20(USB-C gadget (CAT))·pA4·VBUS_A4 @Rear I/O • J20(USB-C gadget (CAT))·pA9·VBUS_A9 @Rear I/O • J20(USB-C gadget (CAT))·pB4·VBUS_B4 @Rear I/O • J20(USB-C gadget (CAT))·pB9·VBUS_B9 @Rear I/O |
| **USB_HOST_DM** | U7(CM5016064)·p136·USB3-0-D_N_136 @CM5 Module • J21(USB-C host, 1.5 A)·pA7·D-_A7 @Rear I/O • J21(USB-C host, 1.5 A)·pB7·D-_B7 @Rear I/O • U21(SRV05-4)·p3·IO2_3 @Rear I/O |
| **USB_HOST_DP** | U7(CM5016064)·p134·USB3-0-D_P_134 @CM5 Module • J21(USB-C host, 1.5 A)·pA6·D+_A6 @Rear I/O • J21(USB-C host, 1.5 A)·pB6·D+_B6 @Rear I/O • U21(SRV05-4)·p1·IO1_1 @Rear I/O |
| **USB_HOST_EN** | U7(CM5016064)·p50·GPIO17_50 @CM5 Module • R42(100k)·p1 @Power & Point-of-Load • U5(AP2553W6)·p3·EN_3 @Power & Point-of-Load |
| **USB_OTG_DM** | U7(CM5016064)·p103·USB2_N_103 @CM5 Module • J20(USB-C gadget (CAT))·pA7·D-_A7 @Rear I/O • J20(USB-C gadget (CAT))·pB7·D-_B7 @Rear I/O • U20(SRV05-4)·p3·IO2_3 @Rear I/O |
| **USB_OTG_DP** | U7(CM5016064)·p105·USB2_P_105 @CM5 Module • J20(USB-C gadget (CAT))·pA6·D+_A6 @Rear I/O • J20(USB-C gadget (CAT))·pB6·D+_B6 @Rear I/O • U20(SRV05-4)·p1·IO1_1 @Rear I/O |
| **VBAT_RTC** | BT1(CR2032 (holder, se)·p1·+_1 @Timing: GPS + RTC • U8(DS3231M)·p14·VBAT_14 @Timing: GPS + RTC |

### Internal nodes (auto-named, inside one circuit)

| Node | Connects |
|---|---|
| (C24-Pad1) | C24(4700p)·p1 • R23(16.2k)·p2 |
| (C4-Pad1) | C4(4700p)·p1 • R3(16.2k)·p2 |
| (C94-Pad1) | C94(10n)·p1 • R93(10.7k)·p2 |
| (D3-K) | C6(100n)·p2 • D3(B560C)·p1·K_1 • L3(SRP1038CC-3R3M 3)·p1·1_1 • U3(TPS54560BDDA)·p8·SW_8 |
| (D4-K) | C26(100n)·p2 • D4(B560C)·p1·K_1 • L4(SRP1038CC-3R3M 3)·p1·1_1 • U4(TPS54560BDDA)·p8·SW_8 |
| (D50-K) | D50(SS14)·p1·K_1 • U6(Raspberry Pi Pic)·p39·VSYS_39 |
| (D51-A) | D51(SS14)·p2·A_2 • T1(Wurth 750313638)·p4·S1_4 |
| (D51-K) | C44(10u)·p1 • D51(SS14)·p1·K_1 • D52(SS14)·p1·K_1 • U13(MCP1804T-3302I/O)·p1·VIN_1 • U13(MCP1804T-3302I/O)·p4·~{SHDN}_4 |
| (D52-A) | D52(SS14)·p2·A_2 • T1(Wurth 750313638)·p6·S2_6 |
| (D55-A) | D55(LED)·p2·A_2 • R55(1k)·p2 |
| (D56-A) | D56(LED)·p2·A_2 • R56(1k)·p2 |
| (D9-K) | C96(100n)·p2 • D9(B560C)·p1·K_1 • L9(SRP1038CC-3R3M 3)·p1·1_1 • U9(TPS54560BDDA)·p8·SW_8 |
| (T1-P1) | T1(Wurth 750313638)·p1·P1_1 • U12(SN6505BDBVR)·p1·D1_1 |
| (T1-P2) | T1(Wurth 750313638)·p3·P2_3 • U12(SN6505BDBVR)·p3·D2_3 |
| (U14-ILIM) | R43(10.5k (ILIM ~2.0)·p1 • U14(AP2553W6)·p5·ILIM_5 |
| (U3-BOOT) | C6(100n)·p1 • U3(TPS54560BDDA)·p1·BOOT_1 |
| (U3-EN) | R1(442k)·p2 • R2(90.9k)·p1 • U3(TPS54560BDDA)·p3·EN_3 |
| (U3-FB) | R5(53.6k)·p2 • R6(10k)·p1 • U3(TPS54560BDDA)·p5·FB_5 |
| (U3-RT{slash}CLK) | R4(115k)·p1 • U3(TPS54560BDDA)·p4·RT/CLK_4 |
| (U4-BOOT) | C26(100n)·p1 • U4(TPS54560BDDA)·p1·BOOT_1 |
| (U4-EN) | R21(442k)·p2 • R22(90.9k)·p1 • U4(TPS54560BDDA)·p3·EN_3 |
| (U4-FB) | R25(53.6k)·p2 • R26(10.2k)·p1 • U4(TPS54560BDDA)·p5·FB_5 |
| (U4-RT{slash}CLK) | R24(115k)·p1 • U4(TPS54560BDDA)·p4·RT/CLK_4 |
| (U5-ILIM) | R41(13.0k (ILIM ~1.6)·p1 • U5(AP2553W6)·p5·ILIM_5 |
| (U9-BOOT) | C96(100n)·p1 • U9(TPS54560BDDA)·p1·BOOT_1 |
| (U9-EN) | R91(442k)·p2 • R92(90.9k)·p1 • U9(TPS54560BDDA)·p3·EN_3 |
| (U9-FB) | R95(31.6k)·p2 • R96(10k)·p1 • U9(TPS54560BDDA)·p5·FB_5 |
| (U9-RT{slash}CLK) | R94(115k)·p1 • U9(TPS54560BDDA)·p4·RT/CLK_4 |

## Board 8 — Power & Supervisor

### Named nets — every connection, one row per net

Read each row and ask one question: *should these pins be joined?*

| Net | Connects (part · pin · pin name @ sheet) |
|---|---|
| **+12V_FAN** | C92(100n)·p1 @Telemetry & Fan • J12(Fan, 4-wire PWM)·p2·Pin_2_2 @Telemetry & Fan • U10(L7812)·p3·OUT_3 @Telemetry & Fan |
| **+13V8_DIG** | J11(Harness to board 5)·p1·Pin_1_1 @Input & Protection • Q10(IRF4905 (P-FET -55)·p2·D_2 @Input & Protection • C61(2.2u 50V)·p1 @Rails • C62(2.2u 50V)·p1 @Rails • C71(2.2u 50V)·p1 @Rails • C72(2.2u 50V)·p1 @Rails • C81(2.2u 50V)·p1 @Rails • C82(2.2u 50V)·p1 @Rails • F2(2A)·p1 @Rails • R61(442k)·p1 @Rails • R71(442k)·p1 @Rails • R81(442k)·p1 @Rails • U6(TPS54560BDDA)·p2·VIN_2 @Rails • U7(TPS54560BDDA)·p2·VIN_2 @Rails • U8(TPS54560BDDA)·p2·VIN_2 @Rails • C91(330n)·p1 @Telemetry & Fan • U10(L7812)·p1·IN_1 @Telemetry & Fan |
| **+13V8_PA** | NT2(Net-Tie (PA star p)·p2·2_2 @Input & Protection • J2(To board 1 PA — 23)·p1·Pin_1_1 @PA Feed — the 23 A Star |
| **+13V8_PROT** | C10(100n)·p1 @Input & Protection • D12(BZX85C12)·p1·K_1 @Input & Protection • NT2(Net-Tie (PA star p)·p1·1_1 @Input & Protection • Q10(IRF4905 (P-FET -55)·p3·S_3 @Input & Protection • R20(LVK25R002FER 2m 2W)·p4 @Input & Protection • R21(100k)·p1 @Input & Protection • C3(1u)·p1 @Supervisor MCU • R3(100k)·p1 @Supervisor MCU • U2(MCP1804T-3302I/OT)·p1·VIN_1 @Supervisor MCU • U2(MCP1804T-3302I/OT)·p4·~{SHDN}_4 @Supervisor MCU |
| **+13V8_RELAY** | F2(2A)·p2 @Rails |
| **+3V3_SB** | C1(100n)·p1 @Supervisor MCU • C4(1u)·p1 @Supervisor MCU • D1(LED green)·p1·K_1 @Supervisor MCU • D1(LED green)·p2·A_2 @Supervisor MCU • J1(UPDI)·p2·Pin_2_2 @Supervisor MCU • R1(1k)·p1 @Supervisor MCU • R2(100k)·p1 @Supervisor MCU • U1(ATtiny1626-SU)·p1·VCC_1 @Supervisor MCU • U2(MCP1804T-3302I/OT)·p5·VOUT_5 @Supervisor MCU • C90(100n)·p1 @Telemetry & Fan • R60(10k)·p1 @Telemetry & Fan • U9(INA180A1)·p5·V+_5 @Telemetry & Fan |
| **+5V_DISP** | C77(47u 10V)·p1 @Rails • C78(47u 10V)·p1 @Rails • L7(SRP1038CC-3R3M 3.3)·p2·2_2 @Rails • R75(53.6k)·p1 @Rails |
| **+5V_PANEL** | C87(47u 10V)·p1 @Rails • C88(47u 10V)·p1 @Rails • L8(SRP1038CC-3R3M 3.3)·p2·2_2 @Rails • R85(53.6k)·p1 @Rails |
| **+9V_ANA** | C67(47u 10V)·p1 @Rails • C68(47u 10V)·p1 @Rails • L6(SRP1038CC-3R3M 3.3)·p2·2_2 @Rails • R65(102k)·p1 @Rails |
| **CM5_HALTED_n** | J11(Harness to board 5)·p5·Pin_5_5 @Input & Protection • U1(ATtiny1626-SU)·p8·PB3_8 @Supervisor MCU |
| **CM5_HALT_REQ** | J11(Harness to board 5)·p4·Pin_4_4 @Input & Protection • U1(ATtiny1626-SU)·p9·PB2_9 @Supervisor MCU |
| **FAN_PWM** | U1(ATtiny1626-SU)·p18·PA2_18 @Supervisor MCU • J12(Fan, 4-wire PWM)·p4·Pin_4_4 @Telemetry & Fan |
| **FAN_TACH** | U1(ATtiny1626-SU)·p6·PB5_6 @Supervisor MCU • J12(Fan, 4-wire PWM)·p3·Pin_3_3 @Telemetry & Fan • R60(10k)·p2 @Telemetry & Fan |
| GND | *(the ground net — 65 pins, not listed)* |
| **GNDA** | NT1(Net-Tie)·p2·2_2 @PA Feed — the 23 A Star |
| **I2C_SUP_SCL** | J11(Harness to board 5)·p8·Pin_8_8 @Input & Protection • U1(ATtiny1626-SU)·p11·PB0_11 @Supervisor MCU |
| **I2C_SUP_SDA** | J11(Harness to board 5)·p7·Pin_7_7 @Input & Protection • U1(ATtiny1626-SU)·p10·PB1_10 @Supervisor MCU |
| **IBAT_SENSE** | U1(ATtiny1626-SU)·p5·PA7_5 @Supervisor MCU • U9(INA180A1)·p1 @Telemetry & Fan |
| **Input & Protection/CROWBAR_G** | C11(100n)·p1 @Input & Protection • D13(2N6504 (crowbar))·p3·G_3 @Input & Protection • R24(1k)·p2 @Input & Protection • R25(1k)·p1 @Input & Protection |
| **Input & Protection/ORING_GATE** | Q12(IRLB3034PBF)·p1·G_1 @Input & Protection • U11(LM5050MK-1/NOPB)·p5·GATE_5 @Input & Protection |
| **Input & Protection/RVP_IN** | D10(5KP15A)·p2·A2_2 @Input & Protection • D13(2N6504 (crowbar))·p1·A_1 @Input & Protection • D14(BZX85C15 (trip ~16)·p1·K_1 @Input & Protection • F1(30 A blade (holder)·p2 @Input & Protection • Q12(IRLB3034PBF)·p3·S_3 @Input & Protection • U11(LM5050MK-1/NOPB)·p4·IN_4 @Input & Protection |
| **Input & Protection/RVP_OUT** | Q12(IRLB3034PBF)·p2·D_2 @Input & Protection • R20(LVK25R002FER 2m 2W)·p1 @Input & Protection • U11(LM5050MK-1/NOPB)·p1·VS_1 @Input & Protection • U11(LM5050MK-1/NOPB)·p6·OUT_6 @Input & Protection |
| **Input & Protection/SS_GATE** | C10(100n)·p2 @Input & Protection • D12(BZX85C12)·p2·A_2 @Input & Protection • Q10(IRF4905 (P-FET -55)·p1·G_1 @Input & Protection • R21(100k)·p2 @Input & Protection • R22(4.7k)·p1 @Input & Protection |
| **Input & Protection/SS_PULL** | Q11(2N7002)·p3·D_3 @Input & Protection • R22(4.7k)·p2 @Input & Protection |
| **ISNS_N** | R20(LVK25R002FER 2m 2W)·p3 @Input & Protection • U9(INA180A1)·p4·-_4 @Telemetry & Fan |
| **ISNS_P** | R20(LVK25R002FER 2m 2W)·p2 @Input & Protection • U9(INA180A1)·p3·+_3 @Telemetry & Fan |
| **Rails/CP6** | C65(47p)·p1 @Rails • R63(8.25k)·p1 @Rails • U6(TPS54560BDDA)·p6·COMP_6 @Rails |
| **Rails/CP7** | C75(47p)·p1 @Rails • R73(8.25k)·p1 @Rails • U7(TPS54560BDDA)·p6·COMP_6 @Rails |
| **Rails/CP8** | C85(47p)·p1 @Rails • R83(8.25k)·p1 @Rails • U8(TPS54560BDDA)·p6·COMP_6 @Rails |
| **RP2350_NOTIFY** | J11(Harness to board 5)·p6·Pin_6_6 @Input & Protection • U1(ATtiny1626-SU)·p7·PB4_7 @Supervisor MCU |
| **SOFTSTART_EN** | Q11(2N7002)·p1·G_1 @Input & Protection • R23(100k)·p1 @Input & Protection • U1(ATtiny1626-SU)·p2·PA4_2 @Supervisor MCU |
| **Supervisor MCU/PWR_BTN_n** | C2(100n)·p1 @Supervisor MCU • R2(100k)·p2 @Supervisor MCU • SW1(PWR (panel button )·p1·1_1 @Supervisor MCU • U1(ATtiny1626-SU)·p3·PA5_3 @Supervisor MCU |
| **SUP_UPDI** | J1(UPDI)·p1·Pin_1_1 @Supervisor MCU • U1(ATtiny1626-SU)·p16·~{RESET}/PA0_16 @Supervisor MCU |
| **unconnected-(U1-PA1-Pad17)** | U1(ATtiny1626-SU)·p17·PA1_17 @Supervisor MCU |
| **unconnected-(U1-PC0-Pad12)** | U1(ATtiny1626-SU)·p12·PC0_12 @Supervisor MCU |
| **unconnected-(U1-PC1-Pad13)** | U1(ATtiny1626-SU)·p13·PC1_13 @Supervisor MCU |
| **unconnected-(U1-PC2-Pad14)** | U1(ATtiny1626-SU)·p14·PC2_14 @Supervisor MCU |
| **unconnected-(U1-PC3-Pad15)** | U1(ATtiny1626-SU)·p15·PC3_15 @Supervisor MCU |
| **unconnected-(U2-NC-Pad3)** | U2(MCP1804T-3302I/OT)·p3·NC_3 @Supervisor MCU |
| **VBAT_SENSE** | C5(100n)·p1 @Supervisor MCU • R3(100k)·p2 @Supervisor MCU • R4(17.8k)·p1 @Supervisor MCU • U1(ATtiny1626-SU)·p4·PA6_4 @Supervisor MCU |

### Internal nodes (auto-named, inside one circuit)

| Node | Connects |
|---|---|
| (C64-Pad1) | C64(18n)·p1 • R63(8.25k)·p2 |
| (C74-Pad1) | C74(18n)·p1 • R73(8.25k)·p2 |
| (C84-Pad1) | C84(18n)·p1 • R83(8.25k)·p2 |
| (D14-A) | D14(BZX85C15 (trip ~)·p2·A_2 • R24(1k)·p1 |
| (D6-K) | C66(100n)·p2 • D6(B560C)·p1·K_1 • L6(SRP1038CC-3R3M 3)·p1·1_1 • U6(TPS54560BDDA)·p8·SW_8 |
| (D7-K) | C76(100n)·p2 • D7(B560C)·p1·K_1 • L7(SRP1038CC-3R3M 3)·p1·1_1 • U7(TPS54560BDDA)·p8·SW_8 |
| (D8-K) | C86(100n)·p2 • D8(B560C)·p1·K_1 • L8(SRP1038CC-3R3M 3)·p1·1_1 • U8(TPS54560BDDA)·p8·SW_8 |
| (J10-Pin_1) | F1(30 A blade (hold)·p1 • J10(13.8 V battery e)·p1·Pin_1_1 |
| (U1-PA3) | R1(1k)·p2 • U1(ATtiny1626-SU)·p19·PA3_19 |
| (U6-BOOT) | C66(100n)·p1 • U6(TPS54560BDDA)·p1·BOOT_1 |
| (U6-EN) | R61(442k)·p2 • R62(90.9k)·p1 • U6(TPS54560BDDA)·p3·EN_3 |
| (U6-FB) | R65(102k)·p2 • R66(10k)·p1 • U6(TPS54560BDDA)·p5·FB_5 |
| (U6-RT{slash}CLK) | R64(115k)·p1 • U6(TPS54560BDDA)·p4·RT/CLK_4 |
| (U7-BOOT) | C76(100n)·p1 • U7(TPS54560BDDA)·p1·BOOT_1 |
| (U7-EN) | R71(442k)·p2 • R72(90.9k)·p1 • U7(TPS54560BDDA)·p3·EN_3 |
| (U7-FB) | R75(53.6k)·p2 • R76(10.2k)·p1 • U7(TPS54560BDDA)·p5·FB_5 |
| (U7-RT{slash}CLK) | R74(115k)·p1 • U7(TPS54560BDDA)·p4·RT/CLK_4 |
| (U8-BOOT) | C86(100n)·p1 • U8(TPS54560BDDA)·p1·BOOT_1 |
| (U8-EN) | R81(442k)·p2 • R82(90.9k)·p1 • U8(TPS54560BDDA)·p3·EN_3 |
| (U8-FB) | R85(53.6k)·p2 • R86(10.2k)·p1 • U8(TPS54560BDDA)·p5·FB_5 |
| (U8-RT{slash}CLK) | R84(115k)·p1 • U8(TPS54560BDDA)·p4·RT/CLK_4 |

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-28 | First edition, written after the owner reported the drawn sheets hard to review by eye — these rows are the authoritative connectivity record. |
