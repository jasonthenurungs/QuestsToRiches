# 뿌리걸음: 귀환 (2026-12-12 사용자 아이디어, 볶음밥의로아 기록 분석): 귀환하면 요람 방향으로 누른 자리로 돌아간다.
#   요람에 내린 시전마다 누른 자리를 캐릭터별로 남기고(me.rootBack), 귀환 상태면 그곳을 1회짜리 귀환형 이동(rootback)으로 넣는다.
#   귀환 주문, 요람에서 먼 하란다르 착지, 다른 대륙 착지는 남기지 않음. 사용 창, 두 번 누르기 안내는 지금 상태로, /qtr hearth, 넣지 않은 까닭
import os as _os
TD = _os.path.dirname(_os.path.abspath(__file__)) + '/'
from lupa import LuaRuntime
lua = LuaRuntime(unpack_returned_tuples=True)
addon, out = lua.execute(open(TD + 'harness2.lua', encoding='utf-8').read())
lua.execute('''
CHARNAME = "봄이간다"
NOWT = 10000
function GetTime() return NOWT end
Enum = { QuestTagType = { Capstone = 99 } }
NAMES = { [2395] = "영원노래 숲", [2437] = "줄아만", [2405] = "공허폭풍", [2413] = "하란다르", [2512] = "똬리의 섬" }
C_Map = { GetMapInfo = function(id) return { name = NAMES[id] or "실버문" } end, GetBestMapForUnit = function() return 9999 end }
Q = {}
C_TaskQuest = {
  GetQuestsOnMap = function(mapID)
    local r = {}
    for id, q in pairs(Q) do table.insert(r, { questID = id, mapID = q.map, x = q.x, y = q.y }) end
    table.sort(r, function(a,b) return a.questID < b.questID end)
    return r
  end,
  GetQuestInfoByQuestID = function(id) return Q[id] and Q[id].title end,
  GetQuestTimeLeftSeconds = function(id) return Q[id] and Q[id].t end,
  GetQuestZoneID = function() return 2405 end,
}
function GetQuestLogRewardMoney(id) return Q[id] and Q[id].money or 0 end
function GetNumQuestLogRewards(id) return 0 end
function GetQuestLogRewardInfo(i, id) return nil end
C_QuestLog.IsQuestFlaggedCompleted = function(id) return false end
C_QuestLog.GetQuestTagInfo = function(id) return {} end
C_AreaPoiInfo = { GetAreaPOIForMap = function() return {} end, GetAreaPOIInfo = function() return nil end }
C_UIWidgetManager = { GetTextWithStateWidgetVisualizationInfo = function() return nil end }
C_TooltipInfo = { GetItemByID = function(id) return { lines = { { leftText = "x" } } } end }
C_Container = { UseContainerItem = function() end, GetContainerNumSlots = function() return 0 end, GetContainerItemID = function() return nil end }
C_Item = { GetItemCount = function() return 0 end, GetItemIconByID = function() return 5555 end, GetItemIDByGUID = function() return nil end,
           GetItemNameByID = function(id) return nil end, RequestLoadItemDataByID = function() end }
function hooksecurefunc() end
C_EventUtils = { IsEventValid = function() return false end }
LATER = {}
C_Timer = { After = function(sec, fn) table.insert(LATER, fn) end }
function RunLater() for k = 1, 3 do local l = LATER; LATER = {}; for _, fn in ipairs(l) do fn() end end end
MerchantFrame = { IsShown = function() return false end }
''')
src = open(TD + '../src/QuestsToRiches/QuestsToRiches.lua', encoding='utf-8').read()
chunk = lua.eval('function(s) local f, e = load(s, "QTR"); if not f then error(e) end; return f end')(src)
chunk("QuestsToRiches")
lua.eval(r'''function(QTR, out)
  QuestsToRichesDB = {
    chars = { ["봄이간다-데스윙"] = { money = 1, class = "WARRIOR", level = 90 } },
    days = {}, turnIns = {}, settings = { tab = "dash", travelRootOn = true },
  }
  QTR:OnInitialize(); QTR:OnEnable(); QTR:PLAYER_ENTERING_WORLD(); RunLater()
  print("==T 0) 1.8.0 설정 travelRootOn은 불러올 때 지움: " .. tostring(QuestsToRichesDB.settings.travelRootOn) .. ", 기본 켬 (travelRootOff " .. tostring(QuestsToRichesDB.settings.travelRootOff) .. ", 설정창 " .. tostring(OPTIONS.args.travelGroup.args.travelRoot.get()) .. ")")
  -- run65와 같은 지도 좌표 흉내
  function CreateVector2D(x, y) return { x = x, y = y } end
  local CONV = {
    [2393] = { c = 0,    f = function(x, y) return 8527.6 - 1875 * (y - 0.665628), -4327.1 - 2806 * (x - 0.35338) end },
    [2395] = { c = 0,    f = function(x, y) return 9500 - 4000 * y, -3000 - 5000 * x end },
    [2437] = { c = 0,    f = function(x, y) return 8287 - 5945 * y, -3644 - 8940 * x end }, -- 2026-11-08 navLog로 맞춘 줄아만
    [2512] = { c = 0,    f = function(x, y) return 5949.8 - 3000 * (y - 0.4848), -12074.1 - 4000 * (x - 0.5822) end },
    [2405] = { c = 2771, f = function(x, y) return 895.8 - 6000 * (y - 0.702), -448.9 - 10000 * (x - 0.5164) end },
    [2576] = { c = 2694, f = function(x, y) return -266.8 - 620 * (y - 0.7045), -444.9 - 940 * (x - 0.6289) end },
    [2413] = { c = 2694, f = function(x, y) return 500 - 5000 * y, 2000 - 6000 * x end },
  }
  C_Map.GetWorldPosFromMapPos = function(m, v)
    local cv = CONV[m]; if not cv then return nil end
    local wx, wy = cv.f(v.x, v.y)
    return cv.c, { x = wx, y = wy }
  end
  C_Map.GetBestMapForUnit = function() return PMAP end
  C_Map.GetPlayerMapPosition = function() return { x = PX, y = PY } end
  UiMapPoint = { CreateFromCoordinates = function(m, x, y) return { uiMapID = m, position = { x = x, y = y } } end }
  C_Map.CanSetUserWaypointOnMap = function() return true end
  C_Map.SetUserWaypoint = function(p) PIN = p end
  C_Map.GetUserWaypoint = function() return PIN end
  C_Map.HasUserWaypoint = function() return PIN ~= nil end
  C_Map.ClearUserWaypoint = function() PIN = nil end
  C_SuperTrack = { SetSuperTrackedUserWaypoint = function() end }
  TICKS = {}
  C_Timer.NewTicker = function(sec, fn) local t = { fn = fn, Cancel = function(self) self.dead = true end }; table.insert(TICKS, t); return t end
  function Tick() for _, t in ipairs(TICKS) do if not t.dead then t.fn() end end end
  TomTom = nil
  function GetBindLocation() return "실버문" end
  function IsInGuild() return true end
  function UnitRace() return "x", "Orc" end
  function UnitClass() return "x", "WARRIOR" end
  -- 귀환석은 쿨타임 중 (마이사라 동굴 순간이동만 보려고)
  ICD = { [6948] = { NOWT - 60, 900 } }
  C_Container.GetItemCooldown = function(id) local c = ICD[id] or { 0, 0 }; return c[1], c[2], 1 end
  KNOWN = {}
  function IsPlayerSpell(id) return KNOWN[id] or false end
  SCD = {}
  SNAMES = { [1254559] = "심연의 동굴의 길" }
  C_Spell = { GetSpellCooldown = function(id) local c = SCD[id] or { 0, 0 }; return { startTime = c[1], duration = c[2] } end,
    GetSpellName = function(id) return SNAMES[id] end, GetSpellTexture = function(id) return 1000 + id end }
  function PlayerHasToy() return false end
  QuestsToRichesTravelButton.SetAttribute = function(self, k, v) rawset(self, "a_" .. k, v) end
  local PRINTS = {}
  local oldPrint = print

  local DB = QuestsToRichesDB
  DB.hearthBinds = { ["실버문"] = { c = 0, x = 8519.4, y = -4324.6, t = 1 } }
  Q[71] = { map = 2437, title = "Z1 줄아만", money = 10000000, t = 86400, x = 0.50, y = 0.45 }
  Q[72] = { map = 2437, title = "Z2 줄아만", money = 10000000, t = 86400, x = 0.55, y = 0.50 }
  local function clean(s) return (tostring(s):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")) end
  local function route(title, map, x, y)
    QTR.RouteClear(true)
    PMAP, PX, PY = map or 2413, x or 0.95, y or 0.95   -- 기본: 하란다르 먼 구석
    QTR.forceScan = true
    print("==T " .. title)
    QTR.RouteStart()
    local labels = {}
    for _, r in ipairs(QTR.route or {}) do table.insert(labels, r.label) end
    print("  route: " .. table.concat(labels, " / "))
  end
  local function button()
    local ta, tb = QuestsToRichesTravelAlert, QuestsToRichesTravelButton
    print("  button: shown=" .. tostring(ta._shown) .. " type=" .. tostring(rawget(tb, "a_type")) .. " spell=" .. tostring(rawget(tb, "a_spell"))
      .. " text=" .. clean(rawget(tb.text, "_text")):gsub("\n", " | "))
  end

  local ROOT, BACK = 1238686, 1238695
  DB.settings.travelWhyOn = true
  KNOWN[ROOT] = true
  OVR = {}
  C_Spell.GetOverrideSpell = function(id) return OVR[id] or id end
  local me = DB.chars["봄이간다-데스윙"]
  local function pos(p)
    return p and (p.c .. " " .. math.floor(p.x + 0.5) .. " " .. math.floor(p.y + 0.5)) or "없음"
  end
  local function state(t)
    local b = me.rootBack
    print("  " .. t .. ": 요람 " .. pos(DB.travelDest and DB.travelDest.root) .. " / 돌아갈 곳 " .. pos(b) .. (b and (" (" .. tostring(b.zone) .. ")") or ""))
  end
  local function cast(id, fromMap, fx, fy, toMap, tx, ty)
    PMAP, PX, PY = fromMap, fx, fy
    QTR.OnPlayerSpellcast(id)
    PMAP, PX, PY = toMap, tx, ty
    RunLater()
  end
  for k in pairs(Q) do Q[k] = nil end
  local EV = { 2395, 0.40, 0.60 } -- 영원노래 숲 (7100,-5000)

  print("==T 1) 영원노래 숲에서 요람으로 (하란다르 0.5, 0.5에 내림) -> 요람과 돌아갈 곳(누른 자리, 지역 이름)을 기억")
  cast(ROOT, EV[1], EV[2], EV[3], 2413, 0.5, 0.5)
  OVR[ROOT] = BACK
  state("1")

  print("==T 2) 귀환(1238695)으로 영원노래 숲에 돌아감 -> 둘 다 그대로")
  cast(BACK, 2413, 0.5, 0.5, EV[1], EV[2], EV[3])
  OVR[ROOT] = nil
  state("2")

  print("==T 3) 귀환 뒤 그 자리에서 바로 다시 요람으로 -> 돌아갈 곳은 같은 자리 (12-01 볶음밥의로아처럼)")
  cast(ROOT, EV[1], EV[2], EV[3], 2413, 0.5, 0.5)
  OVR[ROOT] = BACK
  state("3")

  print("==T 4) 귀환이 1238686으로 오고 하란다르의 요람에서 먼 곳(약 1,000야드)에 내림 -> 요람으로 보지 않아 둘 다 그대로")
  cast(ROOT, 2437, 0.40, 0.47, 2413, 0.5, 0.7)
  state("4")

  print("==T 5) 세계수 뿌리 곁에서 눌러 다른 대륙(c=1)으로 감 -> 둘 다 그대로")
  local oldW = C_Map.GetWorldPosFromMapPos
  C_Map.GetWorldPosFromMapPos = function(m, v) if m == 9998 then return 1, { x = 100, y = 100 } end return oldW(m, v) end
  cast(ROOT, 2413, 0.7645, 0.4740, 9998, 0.5, 0.5)
  state("5")

  -- 귀환 상태, 돌아갈 곳은 영원노래 숲. 그 곁의 골드퀘 두 개와 요람 곁의 골드퀘 하나 (볶음밥의로아 12-12 동선과 같은 모양)
  OVR[ROOT] = BACK
  Q[81] = { map = 2395, title = "E1 영원노래 숲", money = 10000000, t = 86400, x = 0.42, y = 0.60 }
  Q[82] = { map = 2395, title = "E2 영원노래 숲", money = 10000000, t = 86400, x = 0.40, y = 0.63 }
  Q[83] = { map = 2413, title = "H1 요람 근처", money = 10000000, t = 86400, x = 0.52, y = 0.52 }
  route("6) 공허폭풍에서 시작 -> 뿌리걸음: 귀환으로 영원노래 숲, 골드퀘 둘, 뿌리걸음으로 요람", 2405, 0.5164, 0.702)
  button()
  print("==T 7) 눌러서 영원노래 숲 돌아갈 곳에 내림 -> 다시 짜지 않고 다음 단계, 기록에 rootback")
  QTR.OnPlayerSpellcast(BACK)
  OVR[ROOT] = nil
  PMAP, PX, PY = EV[1], EV[2], EV[3]
  RunLater(); Tick(); RunLater()
  print("  지금 단계: " .. tostring(QTR.route and QTR.route[1] and QTR.route[1].label))
  local run = DB.navLog[#DB.navLog]
  local st = run.stops[#run.stops]
  print("  기록: portal " .. tostring(st and st.portal))
  state("7")

  print("==T 8) 짤 때는 뿌리걸음 상태였던 요람 단계가 사용 창에 오면, 그때 귀환 상태면 두 번 누르라고 알림 (지금 상태로 판단)")
  for k in pairs(Q) do Q[k] = nil end
  Q[83] = { map = 2413, title = "H1 요람 근처", money = 10000000, t = 86400, x = 0.52, y = 0.52 }
  route("8a) 뿌리걸음 상태로 짬", 2405, 0.5164, 0.702)
  button()
  OVR[ROOT] = BACK
  QTR.UpdateTravelButton()
  print("  8b) 귀환 상태가 됨")
  button()

  print("==T 9) 귀환 상태인데 돌아갈 곳을 모름 -> 넣지 않은 까닭을 알림")
  me.rootBack = nil
  Q[81] = { map = 2395, title = "E1 영원노래 숲", money = 10000000, t = 86400, x = 0.42, y = 0.60 }
  route("9) 공허폭풍에서 시작", 2405, 0.5164, 0.702)

  print("==T 10) 뿌리걸음 상태면 뿌리걸음: 귀환은 목록에 없음")
  me.rootBack = { c = 0, x = 7100, y = -5000, t = time(), zone = "영원노래 숲" }
  OVR[ROOT] = nil
  route("10) 공허폭풍에서 시작", 2405, 0.5164, 0.702)

  print("==T 11) 설정에서 뿌리걸음을 끄면 뿌리걸음: 귀환도 넣지 않음")
  OVR[ROOT] = BACK
  DB.settings.travelRootOff = true
  route("11) 공허폭풍에서 시작", 2405, 0.5164, 0.702)
  DB.settings.travelRootOff = nil

  print("==T 12) /qtr hearth (귀환 상태, 돌아갈 곳 앎 / 모름)")
  SlashCmdList["QUESTSTORICHES"]("hearth")
  me.rootBack = nil
  SlashCmdList["QUESTSTORICHES"]("hearth")
  print("==T 13) 이름")
  print("  " .. table.concat({ QTR.TravelLabelForTest("rootback", "영원노래 숲") }, " | "))
  print("  " .. table.concat({ QTR.TravelLabelForTest("rootback", nil) }, " | "))
  print("==T end")
end''')(addon, out)
