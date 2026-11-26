# 내비게이션 창 "웨이포인트 복구" 버튼 (2026-11-26 사용자 요청, 인벤 제보: 다른 애드온이 TomTom 화살표를 덮어씀) (run99 준비 부분 사용)
#   평소 숨김, 안내 중에 다른 웨이포인트를 감지하면 강조된 채 나타남 (같은 날 사용자 요청으로 늘 보이던 흐린 버튼에서 바꿈).
#   누르면 경로는 그대로, 다음 목적지로 웨이포인트만 다시 맞추고 채팅 한 줄. /qtr wp도 같음.
#   TomTom: QTR이 등록한 것 중 지워진 것만 조용히 다시 등록, 다른 웨이포인트는 건드리지 않음. 없으면 게임 웨이포인트.
#   감지: QTR이 바꿀 때나 도착해서 저절로 지워질 때는 숨김, 밖에서 바꾸거나 멀리서 지워지면 나타남, 복구하면 숨김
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
    days = {}, turnIns = {}, settings = { tab = "dash" },
  }
  QTR:OnInitialize(); QTR:OnEnable(); QTR:PLAYER_ENTERING_WORLD(); RunLater()
  -- run65와 같은 지도 좌표 흉내
  function CreateVector2D(x, y) return { x = x, y = y } end
  local CONV = {
    [2393] = { c = 0,    f = function(x, y) return 8527.6 - 1875 * (y - 0.665628), -4327.1 - 2806 * (x - 0.35338) end },
    [2395] = { c = 0,    f = function(x, y) return 9500 - 4000 * y, -3000 - 5000 * x end },
    [2437] = { c = 0,    f = function(x, y) return 7000 - 4000 * y, -7000 - 5000 * x end },
    [2512] = { c = 0,    f = function(x, y) return 5949.8 - 3000 * (y - 0.4848), -12074.1 - 4000 * (x - 0.5822) end },
    [2405] = { c = 2771, f = function(x, y) return 895.8 - 6000 * (y - 0.702), -448.9 - 10000 * (x - 0.5164) end },
    [2576] = { c = 2694, f = function(x, y) return -266.8 - 620 * (y - 0.7045), -444.9 - 940 * (x - 0.6289) end },
    [2413] = { c = 2694, f = function(x, y) return 500 - 5000 * y, 2000 - 6000 * x end },
    [2424] = { c = 0,    f = function(x, y) return 12000 - 3000 * y, -5000 - 3000 * x end },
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
  SNAMES = { [1254559] = "심연의 동굴의 길", [1254400] = "윈드러너의 길", [1254563] = "조각난 핵의 길" }
  C_Spell = { GetSpellCooldown = function(id) local c = SCD[id] or { 0, 0 }; return { startTime = c[1], duration = c[2] } end,
    GetSpellName = function(id) return SNAMES[id] end, GetSpellTexture = function(id) return 1000 + id end }
  function PlayerHasToy() return false end
  QuestsToRichesTravelButton.SetAttribute = function(self, k, v) rawset(self, "a_" .. k, v) end
  local DB = QuestsToRichesDB
  function hooksecurefunc(t, name, fn)
    local old = t[name]
    t[name] = function(...) local a, b, c = old(...); fn(...); return a, b, c end
  end
  local function clean(s) return (tostring(s):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")) end
  -- 채팅 줄 세기
  local CHAT = {}
  local realPrint = print
  local function capture(fn) CHAT = {}; print = function(s) table.insert(CHAT, clean(s)) end; fn(); print = realPrint; return CHAT end
  -- TomTom 흉내 (4.4.1 공개 함수와 콜백)
  local TT = { wps = {}, cbs = {}, added = {} }
  local function fire(uid) if TT.cbs.ArrowTargetChanged then TT.cbs.ArrowTargetChanged("ArrowTargetChanged", uid) end end
  TomTom = {
    AddWaypoint = function(self, m, x, y, o) local uid = { m, x, y, title = o.title, from = o.from }; TT.wps[uid] = true
      table.insert(TT.added, tostring(o.title) .. (o.silent and "(조용히)" or "")); return uid end,
    RemoveWaypoint = function(self, uid) TT.wps[uid] = nil; if TT.arrow == uid then TT.arrow = nil; fire(nil) end end,
    IsValidWaypoint = function(self, uid) return TT.wps[uid] == true end,
    SetCrazyArrow = function(self, uid, d, title) TT.arrow = uid; fire(uid) end,
    RegisterCallback = function(owner, ev, fn) TT.cbs[ev] = fn end,
  }
  local btn = QTR.navWpBtn
  btn.LockHighlight = function(self) rawset(self, "_lit", true) end
  btn.UnlockHighlight = function(self) rawset(self, "_lit", false) end
  local function order() local t = {} for _, r in ipairs(QTR.route or {}) do table.insert(t, r.label) end return table.concat(t, " / ") end
  local function arrowName() return TT.arrow and TT.arrow.title or "없음" end
  local function state()
    print("  버튼 보임=" .. tostring(btn._shown) .. " 강조=" .. tostring(rawget(btn, "_lit") or false) .. " 화살표=" .. arrowName())
  end
  local function tip()
    local T = {}
    GameTooltip = { SetOwner = function() end, SetText = function(_, t) table.insert(T, t) end, AddLine = function(_, t) table.insert(T, t) end, Show = function() end, Hide = function() end }
    rawget(btn, "_scr_OnEnter")(btn)
    print("  툴팁: " .. table.concat(T, " | "))
  end
  local function press()
    local before = order()
    local lines = capture(function() rawget(btn, "_scr_OnClick")(btn) end)
    print("  누름: 채팅 " .. #lines .. "줄: " .. table.concat(lines, " // "))
    print("  경로 순서 그대로: " .. tostring(order() == before))
  end
  local function done(q) capture(function() QTR:QUEST_TURNED_IN(nil, q, 0, 0) end) end
  -- 다음 목적지 바로 옆 (약 5야드) / 멀리 (처음 자리). 순간이동으로 보고 경로를 다시 짜지 않게 마지막 위치를 지운다
  local function near() local w = QTR.route[1].wp; PMAP, PX, PY = w[1], w[2] + 0.001, w[3]; QTR.routeLastPos = nil end
  local function far() PMAP, PX, PY = 2437, 0.45, 0.45; QTR.routeLastPos = nil end
  -- 줄아만 세 곳, 줄아만에서 시작
  Q[81] = { map = 2437, title = "A 줄아만", money = 10000000, t = 86400, x = 0.50, y = 0.45 }
  Q[82] = { map = 2437, title = "B 줄아만", money = 10000000, t = 86400, x = 0.55, y = 0.50 }
  Q[83] = { map = 2437, title = "C 줄아만", money = 10000000, t = 86400, x = 0.60, y = 0.40 }
  far()
  QTR.forceScan = true

  print("==T 1) 대기 화면: 버튼 숨김")
  QTR.RoutePopupUpdate(true)
  state()
  print("==T 2) 안내 시작 (TomTom 있음): 바뀐 것이 없으니 숨김. 자리는 경로안내 중지 바로 왼쪽")
  capture(function() QTR.RouteStart() end)
  QTR.RoutePopupUpdate(true)
  print("  경로: " .. order())
  state()
  print("  위치: 경로안내 중지 왼쪽, 간격 " .. tostring(rawget(btn, "_x")) .. ", 세로 " .. tostring(rawget(btn, "_y")) .. ", 폭 " .. tostring(rawget(btn, "_w")))
  print("==T 3) QTR이 다음 목적지로 넘김 (첫 곳 완료): 숨김")
  done(QTR.route[1].questID)
  Tick()
  print("  경로: " .. order())
  state()
  print("==T 4) 다른 애드온이 자기 웨이포인트로 화살표를 바꿈: 강조된 채 나타남, 툴팁 첫 줄")
  local other = TomTom:AddWaypoint(2437, 0.1, 0.1, { title = "다른 애드온 지점" })
  TomTom:SetCrazyArrow(other, 15, "다른 애드온 지점")
  state()
  tip()
  print("==T 5) 다음 목적지 웨이포인트도 지워짐 -> 복구: 지워진 것만 조용히 다시 등록, 화살표 다음 목적지, 다른 지점은 그대로, 숨김")
  TomTom:RemoveWaypoint(QTR.route[1].uid)
  TT.added = {}
  press()
  print("  다시 등록: " .. table.concat(TT.added, ", ") .. " / 다른 애드온 지점 남음: " .. tostring(TT.wps[other] == true))
  state()
  print("==T 6) 도착해서 다음 목적지가 저절로 지워지고 TomTom이 가까운 우리 지점으로 옮김: 숨김")
  TomTom:RemoveWaypoint(QTR.route[1].uid)
  TomTom:SetCrazyArrow(QTR.route[2].uid, 15, "x")
  Tick()
  state()
  print("==T 7) 다음 목적지가 살아 있는데 화살표를 다른 우리 지점으로 바꿈: 나타남, 복구 후 숨김")
  press()
  TomTom:SetCrazyArrow(QTR.route[2].uid, 15, "x")
  Tick()
  state()
  press()
  state()
  print("==T 8) 멀리 있을 때 다른 애드온이 TomTom 웨이포인트를 모두 지움: 나타남 -> 복구: 모두 조용히 다시 등록, 숨김")
  local all = {}
  for uid in pairs(TT.wps) do table.insert(all, uid) end
  for _, uid in ipairs(all) do TomTom:RemoveWaypoint(uid) end
  Tick()
  state()
  TT.added = {}
  press()
  table.sort(TT.added)
  print("  다시 등록: " .. table.concat(TT.added, ", "))
  state()
  print("==T 9) 도착해서 화살표가 저절로 지워짐 (가장 가까운 곳 자동 지정 꺼짐): 숨김. 퀘스트 하러 멀어져도 숨김")
  near()
  TomTom:RemoveWaypoint(QTR.route[1].uid)
  Tick(); state()
  far()
  Tick(); state()
  press()
  print("==T 10) 다음 단계가 귀환석처럼 위치 없는 이동 단계: 보지 않음 (숨김), 복구는 그다음 곳")
  table.insert(QTR.route, 1, { travel = "hearth", label = "귀환석: 실버문", chatLabel = "귀환석 (실버문)" })
  TomTom:SetCrazyArrow(other, 15, "다른 애드온 지점")
  Tick()
  state()
  press()
  table.remove(QTR.route, 1)
  print("==T 11) 다른 지점을 가리킨 채 다 마침: 숨김")
  TomTom:SetCrazyArrow(other, 15, "다른 애드온 지점")
  Tick()
  while QTR.route do done(QTR.route[1].questID) end
  QTR.RoutePopupUpdate(true)
  state()

  print("==T 12) TomTom 없음: 게임 웨이포인트. 바뀐 것이 없으니 숨김")
  TomTom = nil
  capture(function() QTR.RouteClear() end)
  QTR.forceScan = true
  DONEQ = {}
  C_QuestLog.IsQuestFlaggedCompleted = function(id) return false end
  Q[84] = { map = 2437, title = "D 줄아만", money = 10000000, t = 86400, x = 0.52, y = 0.47 }
  Q[85] = { map = 2437, title = "E 줄아만", money = 10000000, t = 86400, x = 0.58, y = 0.52 }
  capture(function() QTR.RouteStart() end)
  QTR.RoutePopupUpdate(true)
  print("  경로: " .. order())
  local function pinStr() return PIN and (PIN.uiMapID .. " " .. PIN.position.x .. "," .. PIN.position.y) or "없음" end
  SUPER = "pin"
  C_SuperTrack.IsSuperTrackingUserWaypoint = function() return SUPER == "pin" end
  C_SuperTrack.IsSuperTrackingAnything = function() return SUPER ~= nil end
  C_SuperTrack.SetSuperTrackedUserWaypoint = function(v) if v then SUPER = "pin" end end
  Tick()
  print("  핀 " .. pinStr()); state()
  print("==T 13) 다른 애드온이 핀을 옮김: 나타남 -> 복구: 핀 되돌림, 채팅 한 줄, 숨김")
  C_Map.SetUserWaypoint({ uiMapID = 2437, position = { x = 0.1, y = 0.1 } })
  Tick()
  state()
  press()
  print("  핀 " .. pinStr()); state()
  print("==T 14) 핀은 그대로인데 다른 퀘스트를 추적: 나타남. 도착해서 핀이 지워지면 숨김, 멀어져도 숨김")
  SUPER = "quest"
  Tick(); state()
  near()
  SUPER = nil; PIN = nil
  Tick(); state()
  far()
  Tick(); state()
  print("==T 15) 멀리 있을 때 핀이 지워짐: 나타남 -> 복구 후 숨김")
  press()
  PIN = nil
  Tick(); state()
  press()
  print("  핀 " .. pinStr()); state()
  print("==T 16) /qtr wp: 버튼과 같음 (채팅 한 줄). 안내 중이 아니면 알림")
  local lines = capture(function() SlashCmdList["QUESTSTORICHES"]("wp") end)
  print("  채팅 " .. #lines .. "줄: " .. table.concat(lines, " // "))
  capture(function() QTR.RouteClear() end)
  lines = capture(function() SlashCmdList["QUESTSTORICHES"]("wp") end)
  print("  중지 뒤 채팅 " .. #lines .. "줄: " .. table.concat(lines, " // "))
  print("==T 17) 경로안내 중지 뒤 대기 화면: 숨김")
  QTR.RoutePopupUpdate(true)
  state()
  print("==T end")
end''')(addon, out)
