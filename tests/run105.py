# 미니맵 버튼을 다른 애드온이 가져갔을 때 (2026-12-12 인벤 쪽지 이즈디기님: 포탈을 타면 버튼이 옮겨져 다른 버튼과 겹침)
#   QTR이 놓은 자리(CENTER, 미니맵, 마지막 x, y)에 그대로일 때만 로딩 화면, 미니맵 크기 변경 때 다시 놓고 끌어 옮긴다 (EllesmereUIMinimap 10.1.3 소스 기준)
import os as _os
TD = _os.path.dirname(_os.path.abspath(__file__)) + '/'
from lupa import LuaRuntime
lua = LuaRuntime(unpack_returned_tuples=True)
base = TD + ''
addon, out = lua.execute(open(base + 'harness3.lua', encoding='utf-8').read())
lua.execute('''
CHARNAME = "봄이간다"
NOWT = 1000
function GetTime() return NOWT end
Enum = { QuestTagType = { Capstone = 99 } }
NAMES = { [2395] = "영원노래 숲", [2437] = "줄아만", [2405] = "공허폭풍", [2413] = "하란다르", [2512] = "똬리의 섬" }
C_Map = { GetMapInfo = function(id) return { name = NAMES[id] or "실버문" } end, GetBestMapForUnit = function() return 9999 end }
Q = {
  [1] = { map = 2405, title = "퀘 A", money = 10000000, t = 3600 - 100, x = 0.2, y = 0.2 },
  [2] = { map = 2405, title = "퀘 B", money = 9840000, t = 3*86400, x = 0.9, y = 0.9 },
  [3] = { map = 2413, title = "퀘 C", money = 10460000, t = 86400, x = 0.25, y = 0.3 },
  [5] = { map = 2444, title = "특별 과제: 수요와 공급", money = 0, t = nil, capstone = true, reward = 279520 },
}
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
function GetNumQuestLogRewards(id) return (Q[id] and Q[id].reward) and 1 or 0 end
function GetQuestLogRewardInfo(i, id) return "x", 1, 1, 4, true, Q[id].reward, 1 end
DONEFLAG = {}
C_QuestLog.IsQuestFlaggedCompleted = function(id) return DONEFLAG[id] or false end
C_QuestLog.GetQuestTagInfo = function(id) if Q[id] and Q[id].capstone then return { worldQuestType = 99 } end return {} end
C_AreaPoiInfo = { GetAreaPOIForMap = function() return {} end, GetAreaPOIInfo = function() return nil end }
C_UIWidgetManager = { GetTextWithStateWidgetVisualizationInfo = function() return nil end }
CACHEITEMS = { [282183] = "실버문 정점 보관함", [888666] = "승리의 스토마리온 정점 보관함" }
C_TooltipInfo = { GetItemByID = function(id)
  if CACHEITEMS[id] then return { lines = { { leftText = CACHEITEMS[id] }, { leftText = "정점 보관함 - 한밤 2 시즌" } } } end
  return { lines = { { leftText = "잡템" .. id }, { leftText = "판매 가격" } } }
end }
BAG = { [0] = { [1] = 12345 } }
C_Container = { UseContainerItem = function() end,
  GetContainerNumSlots = function(b) return b == 0 and 6 or 0 end,
  GetContainerItemID = function(b, s) return BAG[b] and BAG[b][s] end }
C_Item = { GetItemCount = function(id) local n = 0 for _, b in pairs(BAG) do for _, v in pairs(b) do if v == id then n = n + 1 end end end return n end,
           GetItemIconByID = function(id) return 5555 end, GetItemIDByGUID = function() return nil end,
           GetItemNameByID = function(id) return CACHEITEMS[id] end, RequestLoadItemDataByID = function() end }
HOOKS = {}
function hooksecurefunc(t, name, fn) HOOKS[name] = fn end
C_EventUtils = { IsEventValid = function() return false end }
LATER = {}
C_Timer = { After = function(sec, fn) table.insert(LATER, fn) end }
function RunLater() for k = 1, 3 do local l = LATER; LATER = {}; for _, fn in ipairs(l) do fn() end end end
MerchantFrame = { IsShown = function() return false end }
QID = 0; QTITLE = ""; QREWARD = nil
function GetQuestID() return QID end
function GetTitleText() return QTITLE end
function GetNumQuestRewards() return QREWARD and 1 or 0 end
function GetQuestItemLink(kind, i) return QREWARD and ("|cffa335ee|Hitem:" .. QREWARD .. "::::|h[x]|h|r") end
''')

lua.execute("""
Minimap = CreateFrame("Frame", "Minimap")
Minimap.GetWidth = function() return 198 end
Minimap.GetHeight = function() return 198 end
Minimap.HookScript = function(self, n, fn) MMHOOK = MMHOOK or {}; MMHOOK[n] = fn end
""")
src = open(TD + '../src/QuestsToRiches/QuestsToRiches.lua', encoding='utf-8').read()
chunk = lua.eval('function(s) local f, e = load(s, "QTR"); if not f then error(e) end; return f end')(src)
chunk("QuestsToRiches")
lua.eval('''function(QTR, out)
  QuestsToRichesDB = {
    chars = { ["봄이간다-데스윙"] = { money = 1, class = "WARRIOR", level = 90 } },
    days = {}, turnIns = {}, settings = { tab = "dash", minimapAngle = 0 },
  }
  QTR:OnInitialize(); QTR:OnEnable(); QTR:PLAYER_ENTERING_WORLD(); RunLater()
  local mb = QuestsToRichesMinimapButton
  GameTooltip = GameTooltip or { Hide = function() end }
  Minimap.GetCenter = function() return 1000, 600 end
  Minimap.GetEffectiveScale = function() return 1 end
  local function pos(t) local function f(v) return v and string.format("%.1f", v) or "nil" end
    print("  " .. t .. ": x=" .. f(rawget(mb, "_x")) .. " y=" .. f(rawget(mb, "_y"))
    .. " 다른 애드온=" .. tostring(QTR.MinimapTakenByOther())) end
  -- 실제 게임처럼 부모와 기준점을 기억하는 흉내
  local parent, rel = Minimap, Minimap
  mb.GetParent = function() return parent end
  mb.SetParent = function(self, p) parent = p end
  mb.GetPoint = function() return "CENTER", rel, "CENTER", rawget(mb, "_x"), rawget(mb, "_y") end
  mb.SetPoint = function(self, p, r, rp, x, y) rel = r; rawset(self, "_x", x); rawset(self, "_y", y) end
  print("==T 1) QTR이 놓은 버튼 (부모, 기준점 모두 미니맵) -> 로딩 화면 뒤 다시 놓음")
  QuestsToRichesDB.settings.minimapAngle = 0
  QTR.UpdateMinimapPosition()
  rawget(mb, "_scr_OnEvent")(mb, "PLAYER_ENTERING_WORLD")
  pos("1")
  print("==T 2) 버튼 모음 애드온이 자기 막대로 가져감 (부모를 바꾸고 막대에 붙임) -> 로딩 화면, 미니맵 크기 변경에도 그대로")
  local bar = CreateFrame("Frame", "SomeButtonBar")
  mb:SetParent(bar); mb:SetPoint("TOPLEFT", bar, "TOPLEFT", 4, -4)
  rawget(mb, "_scr_OnEvent")(mb, "PLAYER_ENTERING_WORLD")
  RunLater()
  MMHOOK.OnSizeChanged()
  QTR.UpdateMinimapPosition()
  pos("2")
  print("==T 3) 그 상태에서 끌기 -> 옮기지 않음 (각도 그대로)")
  GetCursorPosition = function() return 1000, 800 end
  rawget(mb, "_scr_OnDragStart")(mb)
  print("  끌기 시작: OnUpdate " .. tostring(rawget(mb, "_scr_OnUpdate") ~= nil) .. ", 각도 " .. tostring(QuestsToRichesDB.settings.minimapAngle))
  pos("3")
  print("==T 4) 부모는 미니맵 그대로, 기준점만 다른 틀 (EllesmereUI 묶지 않은 버튼: layoutFrame 줄) -> 그대로")
  mb:SetParent(Minimap); mb:SetPoint("TOPLEFT", bar, "TOPLEFT", 8, -8)
  rawget(mb, "_scr_OnEvent")(mb, "PLAYER_ENTERING_WORLD")
  pos("4")
  print("==T 5) 부모도 기준점도 미니맵이지만 다른 자리 (EllesmereUI 줄이 미니맵 자체에 붙는 경우, 원호 모드) -> 그대로")
  mb:SetPoint("BOTTOMLEFT", Minimap, "BOTTOMLEFT", 10, 12)
  rawget(mb, "_scr_OnEvent")(mb, "PLAYER_ENTERING_WORLD")
  MMHOOK.OnSizeChanged()
  pos("5")
  print("==T 6) 펼침 창을 닫으며 원래 자리(QTR이 놓은 CENTER, 미니맵, x, y)로 되돌림 -> 다시 QTR 것, 로딩 화면에 다시 놓음")
  mb:SetPoint("CENTER", Minimap, "CENTER", 104, 0)
  rawget(mb, "_scr_OnEvent")(mb, "PLAYER_ENTERING_WORLD")
  pos("6")
  print("==T 7) QTR 자리에 그대로인데 미니맵 크기만 바뀜 (SexyMap 등, 1.8.3 때 고친 경우) -> 새 크기로 다시 놓음")
  Minimap.GetWidth = function() return 140 end
  Minimap.GetHeight = function() return 140 end
  MMHOOK.OnSizeChanged()
  pos("7a")
  rawget(mb, "_scr_OnEvent")(mb, "PLAYER_ENTERING_WORLD")
  pos("7b")
  print("==T 8) 끌기도 됨")
  rawget(mb, "_scr_OnDragStart")(mb)
  rawget(mb, "_scr_OnUpdate")(mb)
  rawget(mb, "_scr_OnDragStop")(mb)
  print("  끌기: 각도 " .. tostring(QuestsToRichesDB.settings.minimapAngle))
  pos("8")
  print("==T end")
end''')(addon, out)
