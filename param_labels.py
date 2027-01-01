"""
Krátké přeložené názvy (labely) parametrů - na rozdíl od dlouhých
vysvětlivek v param_translations.py jde o pár slov, které se zobrazí
jako hlavní název řádku v GUI (to, co dřív bylo jen syrové anglické
jméno proměnné jako "escPulseSpan").

Stejný princip jako param_translations.py: klíčem je přesný název
proměnné/define z originálního kódu. Pokud pro daný parametr label
chybí, GUI spadne zpátky na syrové jméno proměnné - nikdy to nespadne.
"""

PARAM_LABELS: dict[str, dict[str, str]] = {
    # ============================================================
    # Vozidla (fáze 1/2) - krátké názvy k už existujícím vysvětlivkám
    # ============================================================
    "startVolumePercentage": {"cs": "Hlasitost startu", "en": "Start volume", "de": "Startlautstärke", "zh": "启动音量"},
    "idleVolumePercentage": {"cs": "Hlasitost volnoběhu", "en": "Idle volume", "de": "Standgaslautstärke", "zh": "怠速音量"},
    "engineIdleVolumePercentage": {"cs": "Hlasitost volnoběhu (motor)", "en": "Idle volume (engine)", "de": "Standgaslautstärke (Motor)", "zh": "怠速音量（引擎）"},
    "fullThrottleVolumePercentage": {"cs": "Hlasitost při plném plynu", "en": "Full throttle volume", "de": "Vollgas-Lautstärke", "zh": "全油门音量"},
    "REV_SOUND": {"cs": "Samostatný zvuk otáček", "en": "Separate rev sound", "de": "Separater Drehzahlsound", "zh": "独立高转速声音"},
    "revVolumePercentage": {"cs": "Hlasitost vysokých otáček", "en": "Rev volume", "de": "Drehzahllautstärke", "zh": "高转速音量"},
    "engineRevVolumePercentage": {"cs": "Hlasitost otáček (motor)", "en": "Rev volume (engine)", "de": "Drehzahllautstärke (Motor)", "zh": "高转速音量（引擎）"},
    "revSwitchPoint": {"cs": "Práh přepnutí na vysoké otáčky", "en": "Rev switch point", "de": "Umschaltpunkt Drehzahl", "zh": "高转速切换阈值"},
    "idleEndPoint": {"cs": "Konec volnoběhu", "en": "Idle end point", "de": "Standgas-Endpunkt", "zh": "怠速结束阈值"},
    "idleVolumeProportionPercentage": {"cs": "Podíl volnoběhu ve směsi", "en": "Idle mix proportion", "de": "Standgas-Mischanteil", "zh": "怠速混音占比"},
    "JAKE_BRAKE_SOUND": {"cs": "Zvuk motorové brzdy", "en": "Jake brake sound", "de": "Motorbremsen-Sound", "zh": "发动机制动声（Jake Brake）"},
    "jakeBrakeVolumePercentage": {"cs": "Hlasitost motorové brzdy (max)", "en": "Jake brake volume (max)", "de": "Motorbremse Lautstärke (max)", "zh": "发动机制动音量（最大）"},
    "jakeBrakeIdleVolumePercentage": {"cs": "Hlasitost motorové brzdy (klid)", "en": "Jake brake volume (idle)", "de": "Motorbremse Lautstärke (Standgas)", "zh": "发动机制动音量（怠速）"},
    "jakeBrakeMinRpm": {"cs": "Min. otáčky pro motorovou brzdu", "en": "Jake brake min. RPM", "de": "Motorbremse Mindestdrehzahl", "zh": "发动机制动最低转速"},
    "dieselKnockVolumePercentage": {"cs": "Hlasitost dieselového klepání", "en": "Diesel knock volume", "de": "Diesel-Klopfen Lautstärke", "zh": "柴油机敲缸音量"},
    "dieselKnockIdleVolumePercentage": {"cs": "Klepání při volnoběhu", "en": "Knock volume at idle", "de": "Klopfen im Leerlauf", "zh": "怠速敲缸音量"},
    "dieselKnockInterval": {"cs": "Interval klepání", "en": "Knock interval", "de": "Klopfintervall", "zh": "敲缸间隔"},
    "dieselKnockStartPoint": {"cs": "Práh klepání", "en": "Knock start point", "de": "Klopf-Startpunkt", "zh": "敲缸起始阈值"},
    "V8": {"cs": "Motor V8", "en": "V8 engine", "de": "V8-Motor", "zh": "V8 发动机"},
    "V2": {"cs": "Motor V2", "en": "V2 engine", "de": "V2-Motor", "zh": "V2 发动机"},
    "dieselKnockAdaptiveVolumePercentage": {"cs": "Hlasitost ostatních klepnutí", "en": "Other knocks volume", "de": "Lautstärke weiterer Klopfimpulse", "zh": "其余敲缸音量"},
    "turboVolumePercentage": {"cs": "Hlasitost turba", "en": "Turbo volume", "de": "Turbo-Lautstärke", "zh": "涡轮音量"},
    "turboIdleVolumePercentage": {"cs": "Turbo při volnoběhu", "en": "Turbo volume at idle", "de": "Turbo im Leerlauf", "zh": "怠速涡轮音量"},
    "chargerVolumePercentage": {"cs": "Hlasitost kompresoru", "en": "Supercharger volume", "de": "Kompressor-Lautstärke", "zh": "机械增压音量"},
    "chargerIdleVolumePercentage": {"cs": "Kompresor při volnoběhu", "en": "Supercharger volume at idle", "de": "Kompressor im Leerlauf", "zh": "怠速机械增压音量"},
    "chargerStartPoint": {"cs": "Práh kompresoru", "en": "Supercharger start point", "de": "Kompressor-Startpunkt", "zh": "机械增压起始阈值"},
    "wastegateVolumePercentage": {"cs": "Hlasitost wastegate", "en": "Wastegate volume", "de": "Wastegate-Lautstärke", "zh": "泄压阀音量"},
    "wastegateIdleVolumePercentage": {"cs": "Wastegate po uvolnění plynu", "en": "Wastegate after throttle release", "de": "Wastegate nach Gaswegnahme", "zh": "松油门泄压音量"},
    "fanVolumePercentage": {"cs": "Hlasitost ventilátoru", "en": "Fan volume", "de": "Lüfter-Lautstärke", "zh": "风扇音量"},
    "fanIdleVolumePercentage": {"cs": "Ventilátor při volnoběhu", "en": "Fan volume at idle", "de": "Lüfter im Leerlauf", "zh": "怠速风扇音量"},
    "fanStartPoint": {"cs": "Práh ventilátoru", "en": "Fan start point", "de": "Lüfter-Startpunkt", "zh": "风扇起始阈值"},
    "GEARBOX_WHINING": {"cs": "Kvílení převodovky", "en": "Gearbox whining", "de": "Getriebeheulen", "zh": "变速箱啸叫"},
    "hornVolumePercentage": {"cs": "Hlasitost klaksonu", "en": "Horn volume", "de": "Hupenlautstärke", "zh": "喇叭音量"},
    "sirenVolumePercentage": {"cs": "Hlasitost sirény", "en": "Siren volume", "de": "Sirenenlautstärke", "zh": "警笛音量"},
    "brakeVolumePercentage": {"cs": "Hlasitost brzdy", "en": "Brake volume", "de": "Bremsen-Lautstärke", "zh": "气刹音量"},
    "parkingBrakeVolumePercentage": {"cs": "Hlasitost parkovací brzdy", "en": "Parking brake volume", "de": "Feststellbremse Lautstärke", "zh": "驻车制动音量"},
    "shiftingVolumePercentage": {"cs": "Hlasitost řazení", "en": "Shifting volume", "de": "Schaltgeräusch-Lautstärke", "zh": "换挡音量"},
    "sound1VolumePercentage": {"cs": "Hlasitost doplňkového zvuku", "en": "Additional sound volume", "de": "Lautstärke Zusatzsound", "zh": "附加音效1音量"},
    "reversingVolumePercentage": {"cs": "Hlasitost couvání", "en": "Reversing volume", "de": "Rückwärtsfahr-Lautstärke", "zh": "倒车提示音量"},
    "indicatorVolumePercentage": {"cs": "Hlasitost blinkru", "en": "Indicator volume", "de": "Blinker-Lautstärke", "zh": "转向灯音量"},
    "indicatorOn": {"cs": "Práh zapnutí blinkru", "en": "Indicator on threshold", "de": "Blinker-Einschaltschwelle", "zh": "转向灯开启阈值"},
    "INDICATOR_DIR": {"cs": "Směr blinkru", "en": "Indicator direction", "de": "Blinkerrichtung", "zh": "转向灯方向"},
    "XENON_LIGHTS": {"cs": "Xenonový záblesk", "en": "Xenon flash", "de": "Xenon-Blitz", "zh": "氙灯闪烁效果"},
    "doubleFlashBlueLight": {"cs": "Typ blikání majáku", "en": "Blue light flash type", "de": "Blaulicht-Blinkmodus", "zh": "蓝灯闪烁模式"},
    "escRampTimeFirstGear": {"cs": "Náběh v 1. rychlosti", "en": "Ramp time, 1st gear", "de": "Rampenzeit 1. Gang", "zh": " Ramp 时间：1 档"},
    "escRampTimeSecondGear": {"cs": "Náběh ve 2. rychlosti", "en": "Ramp time, 2nd gear", "de": "Rampenzeit 2. Gang", "zh": "Ramp 时间：2 档"},
    "escRampTimeThirdGear": {"cs": "Náběh ve 3. rychlosti", "en": "Ramp time, 3rd gear", "de": "Rampenzeit 3. Gang", "zh": "Ramp 时间：3 档"},
    "escBrakeSteps": {"cs": "Rychlost brzdění ESC", "en": "ESC braking speed", "de": "ESC-Bremsgeschwindigkeit", "zh": "ESC 刹车速度"},
    "escAccelerationSteps": {"cs": "Rychlost zrychlení ESC", "en": "ESC acceleration speed", "de": "ESC-Beschleunigungsgeschwindigkeit", "zh": "ESC 加速速度"},
    "automatic": {"cs": "Automatická převodovka", "en": "Automatic transmission", "de": "Automatikgetriebe", "zh": "自动变速箱"},
    "NumberOfAutomaticGears": {"cs": "Počet rychlostí", "en": "Number of gears", "de": "Anzahl der Gänge", "zh": "自动挡档位数"},
    "doubleClutch": {"cs": "Dvouspojková převodovka", "en": "Double-clutch transmission", "de": "Doppelkupplungsgetriebe", "zh": "双离合（离合补油）"},
    "shiftingAutoThrottle": {"cs": "Automatický plyn při řazení", "en": "Auto throttle while shifting", "de": "Automatisches Gas beim Schalten", "zh": "换挡自动补油"},
    "clutchEngagingPoint": {"cs": "Práh zabrání spojky", "en": "Clutch engaging point", "de": "Kupplungs-Greifpunkt", "zh": "离合器接合点"},
    "MAX_RPM_PERCENTAGE": {"cs": "Maximální otáčky", "en": "Maximum RPM", "de": "Maximale Drehzahl", "zh": "最大转速限制"},
    "SUPER_SLOW": {"cs": "Velmi pomalá reakce", "en": "Very slow response", "de": "Sehr träge Reaktion", "zh": "超慢响应模式"},
    "acc": {"cs": "Krok zrychlení", "en": "Acceleration step", "de": "Beschleunigungsschritt", "zh": "加速步进"},
    "dec": {"cs": "Krok zpomalení", "en": "Deceleration step", "de": "Verzögerungsschritt", "zh": "减速步进"},
    "TRACKED_MODE": {"cs": "Režim pásového vozidla", "en": "Tracked vehicle mode", "de": "Kettenfahrzeug-Modus", "zh": "履带车辆模式"},
    "COUPLING_SOUND": {"cs": "Zvuk připojení přívěsu", "en": "Trailer coupling sound", "de": "Ankuppel-Sound", "zh": "挂车对接音效"},
    "couplingVolumePercentage": {"cs": "Hlasitost připojení přívěsu", "en": "Coupling volume", "de": "Kuppel-Lautstärke", "zh": "对接音效音量"},
    "RPM_DEPENDENT_KNOCK": {"cs": "Klepání závislé na otáčkách", "en": "RPM-dependent knock", "de": "Drehzahlabhängiges Klopfen", "zh": "敲缸随转速变化"},
    "minKnockVolumePercentage": {"cs": "Minimální hlasitost klepání", "en": "Minimum knock volume", "de": "Minimale Klopflautstärke", "zh": "敲缸最小音量"},
    "knockStartRpm": {"cs": "Otáčky startu klepání", "en": "Knock start RPM", "de": "Klopf-Startdrehzahl", "zh": "敲缸起始转速"},
    "R6": {"cs": "Motor R6", "en": "R6 engine", "de": "R6-Motor", "zh": "R6 发动机"},
    "R6_2": {"cs": "Motor R6 (varianta)", "en": "R6 engine (variant)", "de": "R6-Motor (Variante)", "zh": "R6 发动机（变体）"},
    "SEPARATE_FULL_BEAM": {"cs": "Dálková světla zvlášť", "en": "Separate high beam", "de": "Separates Fernlicht", "zh": "独立远光灯输出"},
    "trackRattleVolumePercentage": {"cs": "Hlasitost chrastění pásů", "en": "Track rattle volume", "de": "Kettenrasseln-Lautstärke", "zh": "履带哗啦音量"},
    "hydraulicPumpVolumePercentage": {"cs": "Hlasitost hydrauliky", "en": "Hydraulic pump volume", "de": "Hydraulikpumpen-Lautstärke", "zh": "液压泵音量"},
    "hydraulicFlowVolumePercentage": {"cs": "Hlasitost proudění kapaliny", "en": "Hydraulic flow volume", "de": "Hydraulikfluss-Lautstärke", "zh": "液压油流音量"},
    "bucketRattleVolumePercentage": {"cs": "Hlasitost chrastění lopaty", "en": "Bucket rattle volume", "de": "Schaufelrasseln-Lautstärke", "zh": "铲斗晃动音量"},
    "V8_468": {"cs": "Motor V8 468", "en": "V8 468 engine", "de": "V8-468-Motor", "zh": "V8 468 发动机"},
    "LED_INDICATORS": {"cs": "LED blinkry", "en": "LED indicators", "de": "LED-Blinker", "zh": "LED 转向灯"},
    "EXCAVATOR_MODE": {"cs": "Režim rypadla", "en": "Excavator mode", "de": "Bagger-Modus", "zh": "挖掘机模式"},
    "INDICATOR_SIDE_MARKERS": {"cs": "Blinkry jako boční světla", "en": "Indicators as side markers", "de": "Blinker als Seitenmarkierung", "zh": "转向灯兼示廓灯"},
    "LOADER_MODE": {"cs": "Režim nakladače", "en": "Loader mode", "de": "Lader-Modus", "zh": "装载机模式"},
    "DUMP_BED": {"cs": "Sklápěcí korba", "en": "Dump bed", "de": "Kippmulde", "zh": "自卸货厢"},
    "TRACK_RATTLE_2": {"cs": "Druhý zvuk chrastění pásů", "en": "Second track rattle sound", "de": "Zweiter Kettenrasseln-Sound", "zh": "第二路履带哗啦声"},
    "trackRattle2VolumePercentage": {"cs": "Hlasitost 2. chrastění pásů", "en": "Second rattle volume", "de": "Lautstärke 2. Rasseln", "zh": "第二路哗啦音量"},
    "pwmStrokeChainDriveTopSpeed": {"cs": "Max. rychlost pásového pohonu", "en": "Track drive top speed", "de": "Kettenantrieb Höchstgeschwindigkeit", "zh": "履带驱动最高速"},
    "pwmStrokeChainDriveStartRotation": {"cs": "Práh rozjezdu pásů", "en": "Track drive start threshold", "de": "Kettenantrieb Startschwelle", "zh": "履带起步阈值"},
    "trackRattleIntervalMin": {"cs": "Min. interval chrastění", "en": "Min. rattle interval", "de": "Min. Rasselintervall", "zh": "哗啦间隔下限"},
    "trackRattleIntervalMax": {"cs": "Max. interval chrastění", "en": "Max. rattle interval", "de": "Max. Rasselintervall", "zh": "哗啦间隔上限"},
    "JAKEBRAKE_ENGINE_SLOWDOWN": {"cs": "Motorová brzda zpomaluje motor", "en": "Jake brake slows engine", "de": "Motorbremse verlangsamt Motor", "zh": "发动机制动拉低转速"},
    "TIRE_SQUEAL": {"cs": "Kvílení pneumatik", "en": "Tire squeal", "de": "Reifenquietschen", "zh": "轮胎尖叫声"},
    "tireSquealVolumePercentage": {"cs": "Hlasitost kvílení pneumatik", "en": "Tire squeal volume", "de": "Reifenquietsch-Lautstärke", "zh": "轮胎尖叫音量"},
    "HYDROSTATIC_TRACK_MOTORS": {"cs": "Hydrostatické pásové motory", "en": "Hydrostatic track motors", "de": "Hydrostatische Kettenmotoren", "zh": "静液压履带马达"},
    "CRANE_MODE": {"cs": "Režim jeřábu", "en": "Crane mode", "de": "Kran-Modus", "zh": "起重机模式"},
    "engineManualOnOff": {"cs": "Ruční zapnutí/vypnutí motoru", "en": "Manual engine on/off", "de": "Manuelles Motor Ein/Aus", "zh": "发动机手动开关"},
    "pwmSoundTrigger": {"cs": "Spouštění zvuku PWM signálem", "en": "PWM sound trigger", "de": "PWM-Sound-Auslösung", "zh": "PWM 音效触发"},
    "V8_MEDIUM": {"cs": "V8 středně hlasité klepání", "en": "V8 medium loud knock", "de": "V8 mittellautes Klopfen", "zh": "V8 中等强度敲缸"},
    "STEAM_LOCOMOTIVE_MODE": {"cs": "Režim parní lokomotivy", "en": "Steam locomotive mode", "de": "Dampflokomotiv-Modus", "zh": "蒸汽机车模式"},
    "AIRPLANE_MODE": {"cs": "Režim letadla", "en": "Airplane mode", "de": "Flugzeug-Modus", "zh": "飞机模式"},

    # ============================================================
    # 0_generalSettings.h
    # ============================================================
    "WEMOS_D1_MINI_ESP32": {"cs": "Deska Wemos D1 Mini ESP32", "en": "Wemos D1 Mini ESP32 board", "de": "Wemos D1 Mini ESP32 Board", "zh": "Wemos D1 Mini 开发板"},
    "DEBUG": {"cs": "Ladicí výpis (obecný)", "en": "Debug output (general)", "de": "Debug-Ausgabe (allgemein)", "zh": "调试输出（通用）"},
    "CHANNEL_DEBUG": {"cs": "Ladicí výpis kanálů", "en": "Channel debug output", "de": "Kanal-Debug-Ausgabe", "zh": "通道调试输出"},
    "ESC_DEBUG": {"cs": "Ladicí výpis ESC", "en": "ESC debug output", "de": "ESC-Debug-Ausgabe", "zh": "ESC 调试输出"},
    "AUTO_TRANS_DEBUG": {"cs": "Ladicí výpis automatické převodovky", "en": "Automatic transmission debug", "de": "Debug Automatikgetriebe", "zh": "自动变速箱调试"},
    "MANUAL_TRANS_DEBUG": {"cs": "Ladicí výpis manuální převodovky", "en": "Manual transmission debug", "de": "Debug Schaltgetriebe", "zh": "手动变速箱调试"},
    "TRACKED_DEBUG": {"cs": "Ladicí výpis pásového režimu", "en": "Tracked mode debug", "de": "Debug Kettenmodus", "zh": "履带模式调试"},
    "SERVO_DEBUG": {"cs": "Ladicí výpis serv", "en": "Servo debug output", "de": "Servo-Debug-Ausgabe", "zh": "舵机调试输出"},
    "ESPNOW_DEBUG": {"cs": "Ladicí výpis ESP-NOW", "en": "ESP-NOW debug output", "de": "ESP-NOW-Debug-Ausgabe", "zh": "ESP-NOW 调试输出"},
    "CORE_DEBUG": {"cs": "Ladicí výpis jádra (NIKDY nepoužívat)", "en": "Core debug (NEVER use)", "de": "Kern-Debug (NIEMALS verwenden)", "zh": "核心调试（切勿使用）"},
    "eeprom_id": {"cs": "ID paměti EEPROM", "en": "EEPROM ID", "de": "EEPROM-ID", "zh": "EEPROM 版本号"},
    "ERASE_EEPROM_ON_BOOT": {"cs": "Smazat paměť při startu (NEBEZPEČNÉ)", "en": "Erase EEPROM on boot (DANGEROUS)", "de": "EEPROM beim Start löschen (GEFÄHRLICH)", "zh": "开机清除 EEPROM（危险）"},
    "ENABLE_WIRELESS": {"cs": "Povolit WiFi/bezdrátové funkce", "en": "Enable WiFi/wireless features", "de": "WLAN/Funktionen aktivieren", "zh": "启用 WiFi/无线功能"},
    "USE_CSS": {"cs": "Použít CSS styl webu", "en": "Use website CSS styling", "de": "Website-CSS verwenden", "zh": "启用网页 CSS 样式"},
    "MODERN_CSS": {"cs": "Moderní vzhled webu", "en": "Modern website look", "de": "Modernes Website-Design", "zh": "现代网页样式"},
    "default_ssid": {"cs": "Výchozí název WiFi sítě", "en": "Default WiFi name", "de": "Standard-WLAN-Name", "zh": "默认 WiFi 名称"},
    "default_password": {"cs": "Výchozí WiFi heslo", "en": "Default WiFi password", "de": "Standard-WLAN-Passwort", "zh": "默认 WiFi 密码"},

    # ============================================================
    # 3_ESC.h
    # ============================================================
    "QUICRUN_FUSION": {"cs": "ESC Hobbywing Quicrun Fusion", "en": "Hobbywing Quicrun Fusion ESC", "de": "Hobbywing Quicrun Fusion ESC", "zh": "Quicrun Fusion ESC（线性补偿）"},
    "QUICRUN_16BL30": {"cs": "ESC Hobbywing Quicrun 16BL30", "en": "Hobbywing Quicrun 16BL30 ESC", "de": "Hobbywing Quicrun 16BL30 ESC", "zh": "Quicrun 16BL30 ESC（线性补偿）"},
    "ESC_DIR": {"cs": "Otočit směr ESC", "en": "Reverse ESC direction", "de": "ESC-Richtung umkehren", "zh": "反转 ESC 转向"},
    "HYDROSTATIC_MODE": {"cs": "Hydrostatický pohon", "en": "Hydrostatic drive mode", "de": "Hydrostatikantrieb-Modus", "zh": "静液压驱动模式"},
    "directionChangeLimit": {"cs": "Omezení při změně směru", "en": "Direction change limit", "de": "Richtungswechsel-Begrenzung", "zh": "换向保护阈值"},
    "RZ7886_DRIVER_MODE": {"cs": "Budič motoru RZ7886", "en": "RZ7886 motor driver", "de": "RZ7886-Motortreiber", "zh": "RZ7886 马达驱动模式"},
    "RZ7886_FREQUENCY": {"cs": "Frekvence RZ7886", "en": "RZ7886 frequency", "de": "RZ7886-Frequenz", "zh": "RZ7886 开关频率"},
    "RZ7886_DRAGBRAKE_DUTY": {"cs": "Brzdný výkon RZ7886", "en": "RZ7886 drag brake duty", "de": "RZ7886 Bremsleistung", "zh": "RZ7886 滞刹占空比"},
    "brakeMargin": {"cs": "Brzdná rezerva (experimentální)", "en": "Brake margin (experimental)", "de": "Bremsreserve (experimentell)", "zh": "刹车余量（实验性）"},
    "escPulseSpan": {"cs": "Rozsah signálu ESC", "en": "ESC pulse span", "de": "ESC-Impulsbereich", "zh": "ESC 行程宽度（限速）"},
    "escTakeoffPunch": {"cs": "Rozjezdový impuls ESC", "en": "ESC takeoff punch", "de": "ESC-Anfahrimpuls", "zh": "起步推力补偿"},
    "escReversePlus": {"cs": "Přídavek pro couvání", "en": "Reverse power boost", "de": "Rückwärts-Leistungszugabe", "zh": "倒车动力增强"},
    "crawlerEscRampTime": {"cs": "Náběh ESC (crawler)", "en": "Crawler ESC ramp time", "de": "Crawler-ESC-Rampenzeit", "zh": "攀爬 ESC Ramp 时间"},
    "globalAccelerationPercentage": {"cs": "Celkové zrychlení (experimentální)", "en": "Global acceleration (experimental)", "de": "Globale Beschleunigung (experimentell)", "zh": "全局加速度（实验性）"},
    "BATTERY_PROTECTION": {"cs": "Ochrana baterie", "en": "Battery protection", "de": "Akkuschutz", "zh": "电池低压保护"},
    "CUTOFF_VOLTAGE": {"cs": "Vypínací napětí baterie", "en": "Battery cutoff voltage", "de": "Akku-Abschaltspannung", "zh": "电池截止电压"},
    "FULLY_CHARGED_VOLTAGE": {"cs": "Napětí plně nabité baterie", "en": "Fully charged voltage", "de": "Spannung bei voller Ladung", "zh": "满电电压"},
    "RECOVERY_HYSTERESIS": {"cs": "Hystereze obnovení", "en": "Recovery hysteresis", "de": "Erholungs-Hysterese", "zh": "恢复迟滞电压"},
    "RESISTOR_TO_BATTTERY_PLUS": {"cs": "Odpor k plusu baterie", "en": "Resistor to battery plus", "de": "Widerstand zu Akku-Plus", "zh": "分压电阻（电池侧）"},
    "RESISTOR_TO_GND": {"cs": "Odpor k zemi (GND)", "en": "Resistor to ground", "de": "Widerstand zu Masse", "zh": "分压电阻（接地侧）"},
    "DIODE_DROP": {"cs": "Úbytek napětí na diodě", "en": "Diode voltage drop", "de": "Dioden-Spannungsabfall", "zh": "二极管压降"},
    "outOfFuelVolumePercentage": {"cs": "Hlasitost hlášky 'došlo palivo'", "en": "Out-of-fuel message volume", "de": "Lautstärke 'Kraftstoff leer'", "zh": "缺油提示音量"},

    # ============================================================
    # 4_Transmission.h
    # ============================================================
    "VIRTUAL_3_SPEED": {"cs": "Virtuální 3rychlostní převodovka", "en": "Virtual 3-speed gearbox", "de": "Virtuelles 3-Gang-Getriebe", "zh": "虚拟 3 速变速箱"},
    "VIRTUAL_16_SPEED_SEQUENTIAL": {"cs": "Virtuální 16rychlostní (nefunkční)", "en": "Virtual 16-speed (not working)", "de": "Virtuell 16-Gang (nicht funktionsfähig)", "zh": "虚拟 16 速顺序变速箱（不可用）"},
    "OVERDRIVE": {"cs": "Overdrive (rychloběh)", "en": "Overdrive", "de": "Overdrive", "zh": "超速档（最高档超速比）"},
    "automaticReverseAccelerationPercentage": {"cs": "Zrychlení automatu při couvání", "en": "Automatic reverse acceleration", "de": "Automatik-Beschleunigung rückwärts", "zh": "自动挡倒车加速度"},
    "lowRangePercentage": {"cs": "Redukce (nízký rozsah)", "en": "Low range reduction", "de": "Geländeuntersetzung", "zh": "低速挡（分动箱）比例"},
    "SEMI_AUTOMATIC": {"cs": "Poloautomatická převodovka", "en": "Semi-automatic transmission", "de": "Halbautomatikgetriebe", "zh": "半自动变速箱"},
    "MODE1_SHIFTING": {"cs": "Řazení přes MODE1", "en": "MODE1 shifting", "de": "MODE1-Schaltung", "zh": "MODE1 按键换挡"},
    "TRANSMISSION_NEUTRAL": {"cs": "Neutrál převodovky", "en": "Transmission neutral", "de": "Getriebe-Leerlauf", "zh": "变速箱空挡功能"},
    "maxClutchSlippingRpm": {"cs": "Max. prokluz spojky (otáčky)", "en": "Max. clutch slipping RPM", "de": "Max. Kupplungsschlupf (Drehzahl)", "zh": "离合器打滑上限转速"},
    "DOUBLE_CLUTCH": {"cs": "Dvouspojková převodovka", "en": "Double-clutch gearbox", "de": "Doppelkupplungsgetriebe", "zh": "补油换挡（老式变速箱）"},
    "HIGH_SLIPPINGPOINT": {"cs": "Vysoký bod prokluzu", "en": "High slipping point", "de": "Hoher Schlupfpunkt", "zh": "高离合接合点（轿车）"},

    # ============================================================
    # 6_Lights.h
    # ============================================================
    "NEOPIXEL_ENABLED": {"cs": "Neopixel LED pásek", "en": "Neopixel LED strip", "de": "Neopixel-LED-Streifen", "zh": "WS2812 灯带"},
    "NEOPIXEL_ON_CH4": {"cs": "Neopixel na kanálu 4", "en": "Neopixel on channel 4", "de": "Neopixel auf Kanal 4", "zh": "灯带接 CH4 通道"},
    "NEOPIXEL_COUNT": {"cs": "Počet LED (Neopixel)", "en": "Number of LEDs (Neopixel)", "de": "Anzahl LEDs (Neopixel)", "zh": "灯带 LED 数量"},
    "NEOPIXEL_BRIGHTNESS": {"cs": "Jas Neopixel", "en": "Neopixel brightness", "de": "Neopixel-Helligkeit", "zh": "灯带亮度"},
    "MAX_POWER_MILLIAMPS": {"cs": "Max. proud Neopixel", "en": "Max. Neopixel current", "de": "Max. Neopixel-Strom", "zh": "灯带最大电流 (mA)"},
    "NEOPIXEL_HIGHBEAM": {"cs": "Neopixel jako dálková světla", "en": "Neopixel as high beam", "de": "Neopixel als Fernlicht", "zh": "灯带兼远光灯"},
    "neopixelMode": {"cs": "Animace Neopixel", "en": "Neopixel animation mode", "de": "Neopixel-Animationsmodus", "zh": "灯带动画模式"},
    "THIRD_BRAKELIGHT": {"cs": "Třetí brzdové světlo", "en": "Third brake light", "de": "Dritte Bremsleuchte", "zh": "第三高位刹车灯"},
    "ROTATINGBEACON_ON_B1": {"cs": "Rotující maják na B1", "en": "Rotating beacon on B1", "de": "Rundumleuchte auf B1", "zh": "旋转警灯接 B1"},
    "INDICATOR_TOGGLING_MODE": {"cs": "Přepínací režim blinkrů", "en": "Indicator toggling mode", "de": "Blinker-Umschaltmodus", "zh": "转向灯切换模式"},
    "noCabLights": {"cs": "Bez světel v kabině", "en": "No cab lights", "de": "Keine Kabinenbeleuchtung", "zh": "禁用驾驶室灯"},
    "noFogLights": {"cs": "Bez mlhových světel", "en": "No fog lights", "de": "Keine Nebelscheinwerfer", "zh": "禁用雾灯"},
    "xenonLights": {"cs": "Xenonová světla (efekt)", "en": "Xenon lights effect", "de": "Xenonlicht-Effekt", "zh": "氙灯效果"},
    "flickeringWileCranking": {"cs": "Blikání při startování", "en": "Flickering while cranking", "de": "Flackern beim Anlassen", "zh": "启动时灯光闪烁"},
    "ledIndicators": {"cs": "LED blinkry (okamžité)", "en": "LED indicators (instant)", "de": "LED-Blinker (sofort)", "zh": "LED 转向灯（瞬亮）"},
    "swap_L_R_indicators": {"cs": "Prohodit levý/pravý blinkr", "en": "Swap left/right indicators", "de": "Blinker links/rechts tauschen", "zh": "左右转向灯互换"},
    "indicatorsAsSidemarkers": {"cs": "Blinkry jako boční světla", "en": "Indicators as side markers", "de": "Blinker als Seitenmarkierung", "zh": "转向灯兼示廓灯"},
    "separateFullBeam": {"cs": "Dálková světla zvlášť", "en": "Separate high beam", "de": "Separates Fernlicht", "zh": "独立远光输出"},
    "flashingBlueLight": {"cs": "Blikající modrý maják", "en": "Flashing blue light", "de": "Blinkendes Blaulicht", "zh": "蓝警灯双闪模式"},
    "hazardsWhile5thWheelUnlocked": {"cs": "Výstražná světla při odjištění", "en": "Hazards while unlocked", "de": "Warnblinker bei entriegelter Kupplung", "zh": "鞍座解锁时闪双闪"},
    "cabLightsBrightness": {"cs": "Jas světel v kabině", "en": "Cab lights brightness", "de": "Helligkeit Kabinenlicht", "zh": "驾驶室灯亮度"},
    "sideLightsBrightness": {"cs": "Jas obrysových světel", "en": "Side lights brightness", "de": "Helligkeit Seitenlicht", "zh": "侧灯亮度"},
    "rearlightDimmedBrightness": {"cs": "Jas zadních světel (tlumený)", "en": "Rear lights brightness (dimmed)", "de": "Helligkeit Rücklicht (gedimmt)", "zh": "尾灯暗光亮度"},
    "rearlightParkingBrightness": {"cs": "Jas zadních světel (parkování)", "en": "Rear lights brightness (parking)", "de": "Helligkeit Rücklicht (Parken)", "zh": "尾灯示宽亮度"},
    "headlightParkingBrightness": {"cs": "Jas předních světel (parkování)", "en": "Headlight brightness (parking)", "de": "Helligkeit Frontlicht (Parken)", "zh": "大灯示宽亮度"},
    "reversingLightBrightness": {"cs": "Jas couvacích světel", "en": "Reversing light brightness", "de": "Helligkeit Rückfahrlicht", "zh": "倒车灯亮度"},
    "fogLightBrightness": {"cs": "Jas mlhových světel", "en": "Fog light brightness", "de": "Helligkeit Nebelscheinwerfer", "zh": "雾灯亮度"},

    # ============================================================
    # 8_Sound.h
    # ============================================================
    "NO_SIREN": {"cs": "Bez sirény", "en": "No siren", "de": "Keine Sirene", "zh": "禁用警笛"},
    "NO_INDICATOR_SOUND": {"cs": "Bez zvuku blinkru", "en": "No indicator sound", "de": "Kein Blinkerton", "zh": "禁用转向灯提示音"},
    "numberOfVolumeSteps": {"cs": "Počet úrovní hlasitosti", "en": "Number of volume steps", "de": "Anzahl Lautstärkestufen", "zh": "音量档位数"},
    "masterVolumeCrawlerThreshold": {"cs": "Práh hlasitosti pro crawler", "en": "Crawler volume threshold", "de": "Lautstärkeschwelle Crawler", "zh": "攀爬音量切换阈值"},
    "masterVolumePercentage": {"cs": "Úrovně celkové hlasitosti", "en": "Master volume steps", "de": "Gesamtlautstärke-Stufen", "zh": "主音量档位值"},

    # ============================================================
    # 9_Dashboard.h
    # ============================================================
    "SPI_DASHBOARD": {"cs": "SPI palubní deska", "en": "SPI dashboard", "de": "SPI-Armaturenbrett", "zh": "SPI 仪表盘"},
    "FREVIC_DASHBOARD": {"cs": "Frevic palubní deska", "en": "Frevic dashboard", "de": "Frevic-Armaturenbrett", "zh": "Frevic 仪表盘"},
    "dashRotation": {"cs": "Natočení displeje", "en": "Display rotation", "de": "Display-Ausrichtung", "zh": "屏幕旋转方向"},
    "dashPageChannel": {"cs": "Kanál přepínání stránek", "en": "Page switch channel", "de": "Seitenwechsel-Kanal", "zh": "副板屏2切页通道"},
    "dashKeepaliveMillis": {"cs": "Keepalive interval", "en": "Keepalive interval", "de": "Keepalive-Intervall", "zh": "无线心跳发送周期 (毫秒)"},
    "defaultDashBroadcastAddress": {"cs": "MAC adresa sub-desky", "en": "Sub-board MAC address", "de": "Sub-Board MAC-Adresse", "zh": "仪表盘副板 MAC 地址"},
    "MAX_REAL_SPEED": {"cs": "Max. reálná rychlost", "en": "Max. real speed", "de": "Max. reale Geschwindigkeit", "zh": "表盘最高车速 (km/h)"},
    "RPM_MAX": {"cs": "Max. otáčky na budíku", "en": "Max. RPM on gauge", "de": "Max. Drehzahl am Zähler", "zh": "表盘最高转速"},
    "manualGearRatios": {"cs": "Převodové poměry (ruční)", "en": "Manual gear ratios", "de": "Manuelle Übersetzungsverhältnisse", "zh": "手动变速箱齿比"},

    # ============================================================
    # 10_Trailer.h
    # ============================================================
    "TRAILER_LIGHTS_TRAILER_PRESENCE_SWITCH_DEPENDENT": {"cs": "Světla přívěsu podle přítomnosti", "en": "Trailer lights by presence switch", "de": "Anhängerlicht nach Anwesenheitsschalter", "zh": "挂车灯受检测到关开关控制"},
    "defaultUseTrailer1": {"cs": "Používat přívěs 1", "en": "Use trailer 1", "de": "Anhänger 1 verwenden", "zh": "启用挂车 1"},
    "defaultUseTrailer2": {"cs": "Používat přívěs 2", "en": "Use trailer 2", "de": "Anhänger 2 verwenden", "zh": "启用挂车 2"},
    "defaultUseTrailer3": {"cs": "Používat přívěs 3", "en": "Use trailer 3", "de": "Anhänger 3 verwenden", "zh": "启用挂车 3"},
    "defaultBroadcastAddress1": {"cs": "MAC adresa přívěsu 1", "en": "MAC address, trailer 1", "de": "MAC-Adresse Anhänger 1", "zh": "挂车 1 MAC 地址"},
    "defaultBroadcastAddress2": {"cs": "MAC adresa přívěsu 2", "en": "MAC address, trailer 2", "de": "MAC-Adresse Anhänger 2", "zh": "挂车 2 MAC 地址"},
    "defaultBroadcastAddress3": {"cs": "MAC adresa přívěsu 3", "en": "MAC address, trailer 3", "de": "MAC-Adresse Anhänger 3", "zh": "挂车 3 MAC 地址"},

    # ============================================================
    # 2_Remote.h - obecná nastavení
    # ============================================================
    "PROTOTYPE_36": {"cs": "36pinová deska (NEPOUŽÍVAT)", "en": "36-pin board (DO NOT USE)", "de": "36-Pin-Board (NICHT VERWENDEN)", "zh": "36 针原型板（勿用）"},
    "sbusBaud": {"cs": "Rychlost SBUS (baud)", "en": "SBUS baud rate", "de": "SBUS-Baudrate", "zh": "SBUS 波特率"},
    "EMBEDDED_SBUS": {"cs": "Vestavěný SBUS kód", "en": "Embedded SBUS code", "de": "Eingebetteter SBUS-Code", "zh": "内嵌 SBUS 代码"},
    "sbusFailsafeTimeout": {"cs": "Časový limit SBUS failsafe", "en": "SBUS failsafe timeout", "de": "SBUS-Failsafe-Timeout", "zh": "SBUS 失联保护超时"},
    "EXPONENTIAL_THROTTLE": {"cs": "Exponenciální plyn", "en": "Exponential throttle", "de": "Exponentielles Gas", "zh": "油门指数曲线"},
    "EXPONENTIAL_STEERING": {"cs": "Exponenciální řízení", "en": "Exponential steering", "de": "Exponentielle Lenkung", "zh": "转向指数曲线"},
    "CHANNEL_AVERAGING": {"cs": "Průměrování kanálů", "en": "Channel averaging", "de": "Kanal-Mittelwertbildung", "zh": "通道滤波平均"},
    "sbusInverted": {"cs": "Invertovaný SBUS signál", "en": "Inverted SBUS signal", "de": "Invertiertes SBUS-Signal", "zh": "SBUS 反相信号"},
    "pulseNeutral": {"cs": "Neutrální rozsah signálu", "en": "Neutral pulse range", "de": "Neutraler Impulsbereich", "zh": "中位死区宽度"},
    "pulseSpan": {"cs": "Rozsah signálu (+/-)", "en": "Pulse span (+/-)", "de": "Impulsbereich (+/-)", "zh": "行程半宽（±）"},
    "AUTO_ENGINE_ON_OFF": {"cs": "Automatické zapnutí/vypnutí motoru", "en": "Automatic engine on/off", "de": "Automatisches Motor Ein/Aus", "zh": "发动机自动启停"},
    "AUTO_INDICATORS": {"cs": "Automatické blinkry", "en": "Automatic indicators", "de": "Automatische Blinker", "zh": "转向自动打灯"},
    "AUTO_LIGHTS": {"cs": "Automatická světla", "en": "Automatic lights", "de": "Automatisches Licht", "zh": "自动灯光"},

    # Kanálové přiřazení (2_Remote.h, uvnitř profilů vysílačky)
    "STEERING": {"cs": "Kanál řízení", "en": "Steering channel", "de": "Lenkkanal", "zh": "转向通道"},
    "GEARBOX": {"cs": "Kanál přepínače převodovky", "en": "Gearbox switch channel", "de": "Getriebeschalter-Kanal", "zh": "换挡通道"},
    "THROTTLE": {"cs": "Kanál plynu/brzdy", "en": "Throttle/brake channel", "de": "Gas-/Bremskanal", "zh": "油门/刹车通道"},
    "HORN": {"cs": "Kanál klaksonu/majáku", "en": "Horn/blue light channel", "de": "Hupen-/Blaulicht-Kanal", "zh": "喇叭/警灯通道"},
    "POT2": {"cs": "Kanál potenciometru 2", "en": "Potentiometer 2 channel", "de": "Potentiometer-2-Kanal", "zh": "电位器 2 通道"},
    "MODE1": {"cs": "Kanál přepínače Mode 1", "en": "Mode 1 switch channel", "de": "Mode-1-Schalterkanal", "zh": "MODE1 开关通道"},
    "MODE2": {"cs": "Kanál přepínače Mode 2", "en": "Mode 2 switch channel", "de": "Mode-2-Schalterkanal", "zh": "MODE2 开关通道"},
    "MOMENTARY1": {"cs": "Kanál tlačítka Momentary 1", "en": "Momentary 1 button channel", "de": "Momentary-1-Tasterkanal", "zh": "瞬时按钮通道"},
    "HAZARDS": {"cs": "Kanál výstražných světel", "en": "Hazard lights channel", "de": "Warnblinker-Kanal", "zh": "双闪通道"},
    "INDICATOR_LEFT": {"cs": "Kanál levého blinkru", "en": "Left indicator channel", "de": "Kanal linker Blinker", "zh": "左转向通道"},
    "INDICATOR_RIGHT": {"cs": "Kanál pravého blinkru", "en": "Right indicator channel", "de": "Kanal rechter Blinker", "zh": "右转向通道"},
    "CH_14": {"cs": "Kanál 14", "en": "Channel 14", "de": "Kanal 14", "zh": "通道 14"},
    "CH_15": {"cs": "Kanál 15", "en": "Channel 15", "de": "Kanal 15", "zh": "通道 15"},
    "CH_16": {"cs": "Kanál 16", "en": "Channel 16", "de": "Kanal 16", "zh": "通道 16"},
    "channelAutoZero": {"cs": "Automatické vynulování", "en": "Auto zero", "de": "Automatische Nullpunkteinstellung", "zh": "自动中位校准"},
    "channelReversed": {"cs": "Invertovaný kanál", "en": "Reversed channel", "de": "Invertierter Kanal", "zh": "通道反向"},
    "FUNCTION_L": {"cs": "Kanál doplňkových funkcí (levý)", "en": "Secondary function channel (left)", "de": "Zusatzfunktions-Kanal (links)", "zh": "辅助功能通道（左）"},
    "FUNCTION_R": {"cs": "Kanál doplňkových funkcí (pravý)", "en": "Secondary function channel (right)", "de": "Zusatzfunktions-Kanal (rechts)", "zh": "辅助功能通道（右）"},

    # ============================================================
    # 7_Servos.h
    # ============================================================
    "CH1L": {"cs": "Kanál 1 - vlevo", "en": "Channel 1 - left", "de": "Kanal 1 - links", "zh": "CH1 舵机 - 左限位"},
    "CH1C": {"cs": "Kanál 1 - střed", "en": "Channel 1 - center", "de": "Kanal 1 - Mitte", "zh": "CH1 舵机 - 中位"},
    "CH1R": {"cs": "Kanál 1 - vpravo", "en": "Channel 1 - right", "de": "Kanal 1 - rechts", "zh": "CH1 舵机 - 右限位"},
    "CH1_RAMP_TIME": {"cs": "Rychlost serva kanálu 1", "en": "Channel 1 servo speed", "de": "Servogeschwindigkeit Kanal 1", "zh": "CH1 舵机速度"},
    "CH2L": {"cs": "Kanál 2 - vlevo", "en": "Channel 2 - left", "de": "Kanal 2 - links", "zh": "CH2 舵机 - 左限位"},
    "CH2C": {"cs": "Kanál 2 - střed", "en": "Channel 2 - center", "de": "Kanal 2 - Mitte", "zh": "CH2 舵机 - 中位"},
    "CH2R": {"cs": "Kanál 2 - vpravo", "en": "Channel 2 - right", "de": "Kanal 2 - rechts", "zh": "CH2 舵机 - 右限位"},
    "CH2_RAMP_TIME": {"cs": "Rychlost serva kanálu 2", "en": "Channel 2 servo speed", "de": "Servogeschwindigkeit Kanal 2", "zh": "CH2 舵机速度"},
    "CH3L": {"cs": "Kanál 3 - vlevo", "en": "Channel 3 - left", "de": "Kanal 3 - links", "zh": "CH3 舵机 - 左限位"},
    "CH3C": {"cs": "Kanál 3 - střed", "en": "Channel 3 - center", "de": "Kanal 3 - Mitte", "zh": "CH3 舵机 - 中位"},
    "CH3R": {"cs": "Kanál 3 - vpravo", "en": "Channel 3 - right", "de": "Kanal 3 - rechts", "zh": "CH3 舵机 - 右限位"},
    "CH3_RAMP_TIME": {"cs": "Rychlost serva kanálu 3", "en": "Channel 3 servo speed", "de": "Servogeschwindigkeit Kanal 3", "zh": "CH3 舵机速度"},
    "CH3_BEACON": {"cs": "Maják na kanálu 3", "en": "Beacon on channel 3", "de": "Blinklicht auf Kanal 3", "zh": "CH3 接警灯"},
    "CH4L": {"cs": "Kanál 4 - vlevo", "en": "Channel 4 - left", "de": "Kanal 4 - links", "zh": "CH4 舵机 - 左限位"},
    "CH4C": {"cs": "Kanál 4 - střed", "en": "Channel 4 - center", "de": "Kanal 4 - Mitte", "zh": "CH4 舵机 - 中位"},
    "CH4R": {"cs": "Kanál 4 - vpravo", "en": "Channel 4 - right", "de": "Kanal 4 - rechts", "zh": "CH4 舵机 - 右限位"},
    "CH4_RAMP_TIME": {"cs": "Rychlost serva kanálu 4", "en": "Channel 4 servo speed", "de": "Servogeschwindigkeit Kanal 4", "zh": "CH4 舵机速度"},
    "ESC_L": {"cs": "ESC - vlevo", "en": "ESC - left", "de": "ESC - links", "zh": "ESC 校准 - 左"},
    "ESC_C": {"cs": "ESC - střed", "en": "ESC - center", "de": "ESC - Mitte", "zh": "ESC 校准 - 中"},
    "ESC_R": {"cs": "ESC - vpravo", "en": "ESC - right", "de": "ESC - rechts", "zh": "ESC 校准 - 右"},
    "ESC_MIN": {"cs": "ESC - minimum", "en": "ESC - minimum", "de": "ESC - Minimum", "zh": "ESC - 最小脉宽"},
    "ESC_MAX": {"cs": "ESC - maximum", "en": "ESC - maximum", "de": "ESC - Maximum", "zh": "ESC - 最大脉宽"},
    "MODE2_HYDRAULIC": {"cs": "Mode 2 - hydraulika", "en": "Mode 2 - hydraulic", "de": "Mode 2 - Hydraulik", "zh": "MODE2 = 液压"},
    "MODE2_TRAILER_UNLOCKING": {"cs": "Mode 2 - odjištění přívěsu", "en": "Mode 2 - trailer unlocking", "de": "Mode 2 - Anhänger entriegeln", "zh": "MODE2 = 鞍座解锁"},
    "MODE2_WINCH": {"cs": "Mode 2 - naviják", "en": "Mode 2 - winch", "de": "Mode 2 - Seilwinde", "zh": "MODE2 = 绞盘"},
    "NO_WINCH_DELAY": {"cs": "Bez zpoždění navijáku", "en": "No winch delay", "de": "Keine Seilwinden-Verzögerung", "zh": "禁用绞盘延时"},
    "PINGON_MODE": {"cs": "Režim Pingon", "en": "Pingon mode", "de": "Pingon-Modus", "zh": "PIN/GON 模式"},
    "SERVO_FREQUENCY": {"cs": "Frekvence serva", "en": "Servo frequency", "de": "Servofrequenz", "zh": "舵机 PWM 频率"},
    "STEERING_RAMP_TIME": {"cs": "Rychlost serva řízení", "en": "Steering servo speed", "de": "Lenkservo-Geschwindigkeit", "zh": "转向舵机速度"},
    "boomDownwardsHydraulic": {"cs": "Hydraulika výložníku dolů", "en": "Boom downward hydraulic", "de": "Hydraulik Ausleger abwärts", "zh": "大臂下放液压"},
    "reverseBoomSoundDirection": {"cs": "Obrátit směr zvuku výložníku", "en": "Reverse boom sound direction", "de": "Auslegersound-Richtung umkehren", "zh": "反转大臂音效方向"},

    # ============================================================
    # 5_Shaker.h
    # ============================================================
    "shakerStart": {"cs": "Otřesy při startu", "en": "Shaker power at start", "de": "Vibration beim Start", "zh": "启动时震动强度"},
    "shakerIdle": {"cs": "Otřesy při volnoběhu", "en": "Shaker power at idle", "de": "Vibration im Leerlauf", "zh": "怠速震动强度"},
    "shakerFullThrottle": {"cs": "Otřesy při plném plynu", "en": "Shaker power at full throttle", "de": "Vibration bei Vollgas", "zh": "全油门震动强度"},
    "shakerStop": {"cs": "Otřesy při vypnutí motoru", "en": "Shaker power at engine stop", "de": "Vibration beim Motorstopp", "zh": "熄火震动强度"},
}


def get_param_label(name: str, lang: str, fallback: str) -> str:
    entry = PARAM_LABELS.get(name)
    if entry and lang in entry:
        return entry[lang]
    # Položka pole, např. "channelAutoZero[CH1]" -> zkusíme základní
    # název "channelAutoZero" + připojíme původní číslo kanálu.
    if "[" in name and name.endswith("]"):
        base, suffix = name[:-1].split("[", 1)
        base_entry = PARAM_LABELS.get(base)
        if base_entry and lang in base_entry:
            return f"{base_entry[lang]} - {suffix}"
    return fallback


OPTION_LABELS: dict[str, dict[str, str]] = {
    # --- 2_Remote.h: profily vysílačky ---
    "FLYSKY_FS_I6X": {"cs": "Flysky FS-i6X", "en": "Flysky FS-i6X", "de": "Flysky FS-i6X", "zh": "Flysky FS-i6X"},
    "FLYSKY_FS_I6S": {"cs": "Flysky FS-i6S", "en": "Flysky FS-i6S", "de": "Flysky FS-i6S", "zh": "Flysky FS-i6S"},
    "FLYSKY_FS_I6S_LOADER": {"cs": "Flysky FS-i6S pro nakladač Volvo L120H (BURNIE222) - použij protokol IBUS", "en": "Flysky FS-i6S for a Volvo L120H loader (BURNIE222) - use IBUS protocol", "de": "Flysky FS-i6S für einen Volvo L120H Lader (BURNIE222) - IBUS-Protokoll verwenden", "zh": "Flysky FS-i6S 装载机版（Volvo L120H，IBUS）"},
    "FLYSKY_FS_I6S_DOZER": {"cs": "Flysky FS-i6S pro dozer - použij protokol IBUS", "en": "Flysky FS-i6S for a dozer - use IBUS protocol", "de": "Flysky FS-i6S für einen Dozer - IBUS-Protokoll verwenden", "zh": "Flysky FS-i6S 推土机版（IBUS）"},
    "WB_EXCAVATOR": {"cs": "WB rypadlo - použij protokol SBUS", "en": "WB excavator - use SBUS protocol", "de": "WB-Bagger - SBUS-Protokoll verwenden", "zh": "WB 挖掘机（SBUS）"},
    "FLYSKY_FS_I6S_EXCAVATOR": {"cs": "Flysky FS-i6S pro rypadlo KABOLITE K336 - použij protokol IBUS", "en": "Flysky FS-i6S for a KABOLITE K336 excavator - use IBUS protocol", "de": "Flysky FS-i6S für einen KABOLITE K336 Bagger - IBUS-Protokoll verwenden", "zh": "Flysky FS-i6S 挖掘机版（KABOLITE K336，IBUS）"},
    "FRSKY_TANDEM_EXCAVATOR": {"cs": "Frsky Tandem XE pro hydraulické rypadlo - použij protokol SBUS", "en": "Frsky Tandem XE for a hydraulic excavator - use SBUS protocol", "de": "Frsky Tandem XE für einen Hydraulikbagger - SBUS-Protokoll verwenden", "zh": "Frsky Tandem XE 液压挖掘机（SBUS）"},
    "FRSKY_TANDEM_HARMONY_LOADER": {"cs": "Frsky Tandem XE pro Lukas Cajkar Harmony 370 - použij protokol SBUS", "en": "Frsky Tandem XE for the Lukas Cajkar Harmony 370 - use SBUS protocol", "de": "Frsky Tandem XE für den Lukas Cajkar Harmony 370 - SBUS-Protokoll verwenden", "zh": "Frsky Tandem XE Harmony 370 装载机（SBUS）"},
    "FRSKY_TANDEM_CRANE": {"cs": "Frsky Tandem XE pro terénní jeřáb Mushroom3D - použij protokol SBUS", "en": "Frsky Tandem XE for a Mushroom3D rough terrain crane - use SBUS protocol", "de": "Frsky Tandem XE für einen Mushroom3D-Geländekran - SBUS-Protokoll verwenden", "zh": "Frsky Tandem XE 越野起重机（SBUS）"},
    "FLYSKY_GT5": {"cs": "Flysky GT5 / Reely GT6 EVO / Absima CR6P", "en": "Flysky GT5 / Reely GT6 EVO / Absima CR6P", "de": "Flysky GT5 / Reely GT6 EVO / Absima CR6P", "zh": "Flysky GT5 / Reely GT6 EVO / Absima CR6P"},
    "RGT_EX86100": {"cs": "MT-305 (dodáváno s crawlerem RGT EX86100) - použij protokol PWM", "en": "MT-305 (comes with the RGT EX86100 crawler) - use PWM protocol", "de": "MT-305 (im Lieferumfang des RGT EX86100 Crawlers) - PWM-Protokoll verwenden", "zh": "MT-305 遥控器（RGT EX86100 配套，PWM）"},
    "GRAUPNER_MZ_12": {"cs": "Graupner MZ-12 PRO", "en": "Graupner MZ-12 PRO", "de": "Graupner MZ-12 PRO", "zh": "Graupner MZ-12 PRO"},
    "MICRO_RC": {"cs": "DIY vysílačka \"Micro RC\" (verze auto) - nepoužívat se standardní vysílačkou!", "en": "DIY \"Micro RC\" remote (car-style) - don't use with a standard remote!", "de": "DIY-Sender \"Micro RC\" (Auto-Stil) - nicht mit einem Standardsender verwenden!", "zh": "自制 Micro RC 遥控器（车式，勿配普通遥控器）"},
    "MICRO_RC_STICK": {"cs": "DIY vysílačka \"Micro RC\" (verze páka) - nepoužívat se standardní vysílačkou!", "en": "DIY \"Micro RC\" remote (stick-based) - don't use with a standard remote!", "de": "DIY-Sender \"Micro RC\" (Knüppel-basiert) - nicht mit einem Standardsender verwenden!", "zh": "自制 Micro RC 遥控器（摇杆式，勿配普通遥控器）"},
    "FLYSKY_FS_I6S_EXCAVATOR_TEST": {"cs": "Flysky FS-i6S pro rypadlo KABOLITE K336 (jen pro testování)", "en": "Flysky FS-i6S for a KABOLITE K336 excavator (testing only)", "de": "Flysky FS-i6S für einen KABOLITE K336 Bagger (nur zum Testen)", "zh": "Flysky FS-i6S 挖掘机版（仅测试）"},

    # --- 2_Remote.h: komunikační protokol ---
    "PWM": {"cs": "Klasický PWM signál (žádný z ostatních protokolů níže není aktivní)", "en": "Classic PWM signal (none of the other protocols below are active)", "de": "Klassisches PWM-Signal (keines der anderen Protokolle unten ist aktiv)", "zh": "经典 PWM（下方协议均未启用时）"},
    "SBUS_COMMUNICATION": {"cs": "SBUS (ovládací signály přichází přes rozhraní SBUS)", "en": "SBUS (control signals arrive via the SBUS interface)", "de": "SBUS (Steuersignale kommen über die SBUS-Schnittstelle)", "zh": "SBUS（信号经 SBUS 接口输入）"},
    "IBUS_COMMUNICATION": {"cs": "IBUS (ovládací signály přichází přes rozhraní IBUS)", "en": "IBUS (control signals arrive via the IBUS interface)", "de": "IBUS (Steuersignale kommen über die IBUS-Schnittstelle)", "zh": "IBUS（信号经 IBUS 接口输入）"},
    "SUMD_COMMUNICATION": {"cs": "SUMD (ovládací signály přichází přes rozhraní SUMD)", "en": "SUMD (control signals arrive via the SUMD interface)", "de": "SUMD (Steuersignale kommen über die SUMD-Schnittstelle)", "zh": "SUMD（信号经 SUMD 接口输入）"},
    "PPM_COMMUNICATION": {"cs": "PPM (ovládací signály přichází přes rozhraní PPM)", "en": "PPM (control signals arrive via the PPM interface)", "de": "PPM (Steuersignale kommen über die PPM-Schnittstelle)", "zh": "PPM（信号经 PPM 接口输入）"},

    # --- 7_Servos.h: profily serv ---
    "SERVOS_DEFAULT": {"cs": "Výchozí profil serv", "en": "Default servo profile", "de": "Standard-Servoprofil", "zh": "默认舵机配置"},
    "SERVOS_LANDY_MN_MODEL": {"cs": "MN Model Land Rover Defender 1:12", "en": "MN Model Land Rover Defender 1:12", "de": "MN Model Land Rover Defender 1:12", "zh": "MN Model 路虎卫士 1:12"},
    "SERVOS_LANDY_DOUBLE_EAGLE": {"cs": "Double Eagle Land Rover Defender 1:8", "en": "Double Eagle Land Rover Defender 1:8", "de": "Double Eagle Land Rover Defender 1:8", "zh": "Double Eagle 路虎卫士 1:8"},
    "SERVOS_C34": {"cs": "WPL C34 Toyota Land Cruiser", "en": "WPL C34 Toyota Land Cruiser", "de": "WPL C34 Toyota Land Cruiser", "zh": "WPL C34 丰田陆巡"},
    "SERVOS_URAL": {"cs": "WPL Ural", "en": "WPL Ural", "de": "WPL Ural", "zh": "WPL 乌拉尔"},
    "SERVOS_RGT_EX86100": {"cs": "RGT EX86100", "en": "RGT EX86100", "de": "RGT EX86100", "zh": "RGT EX86100"},
    "SERVOS_ACTROS": {"cs": "Hercules Hobby Actros 3363", "en": "Hercules Hobby Actros 3363", "de": "Hercules Hobby Actros 3363", "zh": "Hercules Hobby Actros 3363"},
    "SERVOS_KING_HAULER": {"cs": "TAMIYA King Hauler", "en": "TAMIYA King Hauler", "de": "TAMIYA King Hauler", "zh": "田宫 King Hauler"},
    "SERVOS_RACING_TRUCK": {"cs": "Carson Mercedes Racing Truck", "en": "Carson Mercedes Racing Truck", "de": "Carson Mercedes Racing Truck", "zh": "Carson 奔驰竞速卡车"},
    "SERVOS_MECCANO_DUMPER": {"cs": "Meccano 3 Ton Dumper", "en": "Meccano 3 Ton Dumper", "de": "Meccano 3 Ton Dumper", "zh": "Meccano 3 吨自卸车"},
    "SERVOS_OPEN_RC_TRACTOR": {"cs": "Open RC Tractor", "en": "Open RC Tractor", "de": "Open RC Tractor", "zh": "Open RC 拖拉机"},
    "SERVOS_EXCAVATOR": {"cs": "Rypadlo s elektrickými akčními členy", "en": "Excavator with electric actuators", "de": "Bagger mit elektrischen Aktuatoren", "zh": "电动推杆挖掘机"},
    "SERVOS_EXCAVATOR_1060_ESC": {"cs": "Rypadlo s elektrickými akčními členy (ESC Hobbywing 1060)", "en": "Excavator with electric actuators (Hobbywing 1060 ESC)", "de": "Bagger mit elektrischen Aktuatoren (Hobbywing 1060 ESC)", "zh": "电动推杆挖掘机（Hobbywing 1060 ESC）"},
    "SERVOS_HYDRAULIC_EXCAVATOR": {"cs": "Hydraulické rypadlo", "en": "Hydraulic excavator", "de": "Hydraulikbagger", "zh": "液压挖掘机"},
    "SERVOS_WB_EXCAVATOR": {"cs": "WB rypadlo", "en": "WB excavator", "de": "WB-Bagger", "zh": "WB 挖掘机"},
    "SERVOS_CRANE": {"cs": "Terénní jeřáb Mushroom3D", "en": "Mushroom3D rough terrain crane", "de": "Mushroom3D-Geländekran", "zh": "Mushroom3D 越野起重机"},

    # --- 5_Shaker.h: profily shakeru ---
    "GT_POWER_STOCK": {"cs": "GT-Power shaker s mosazným závažím (originál)", "en": "GT-Power shaker with brass weight (stock)", "de": "GT-Power-Shaker mit Messinggewicht (Original)", "zh": "GT-Power 震动马达（铜配重原装）"},
    "GT_POWER_PLASTIC": {"cs": "GT-Power shaker s 3D tištěným plastovým závažím", "en": "GT-Power shaker with 3D printed plastic weight", "de": "GT-Power-Shaker mit 3D-gedrucktem Kunststoffgewicht", "zh": "GT-Power 震动马达（3D 打印配重）"},
}


def get_option_label(name: str, lang: str, fallback: str) -> str:
    entry = OPTION_LABELS.get(name)
    if entry and lang in entry:
        return entry[lang]
    return fallback
