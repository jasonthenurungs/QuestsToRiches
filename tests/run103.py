# 부자되기 탭 실버문 주간 줄에 2주 주기 몇 주차인지 (2026-12-09 사용자 요청: 깔끔하면서도 명료하게)
#   줄 이름 끝 "1주차"(모두 받을 수 있음) / "2주차"(지난주에 한 캐릭터는 못 받음), 둘 다 초록, 툴팁에 한 줄 설명 (run98 준비 부분 사용)
import os as _os
TD = _os.path.dirname(_os.path.abspath(__file__)) + '/'
from lupa import LuaRuntime
lua = LuaRuntime(unpack_returned_tuples=True)
addon, out = lua.execute(open(TD + 'harness2.lua', encoding='utf-8').read())
lua.execute('''
CHARNAME = "봄이간다"
NOWT = 1000
function GetTime() return NOWT end
Enum = { QuestTagType = { Capstone = 99 } }
C_Map = { GetMapInfo = function(id) return { name = "실버문" } end, GetBestMapForUnit = function() return 9999 end }
C_TaskQuest = {
  GetQuestsOnMap = function(mapID) return {} end,
  GetQuestInfoByQuestID = function(id) return nil end,
  GetQuestTimeLeftSeconds = function(id) return nil end,
  GetQuestZoneID = function() return 2405 end,
}
function GetQuestLogRewardMoney(id) return 0 end
function GetNumQuestLogRewards(id) return 0 end
function GetQuestLogRewardInfo(i, id) return nil end
C_QuestLog.IsQuestFlaggedCompleted = function(id) return false end
C_QuestLog.GetQuestTagInfo = function(id) return {} end
ONQUEST = {}
C_QuestLog.IsOnQuest = function(id) return ONQUEST[id] == true end
C_AreaPoiInfo = { GetAreaPOIForMap = function() return {} end, GetAreaPOIInfo = function() return nil end }
C_UIWidgetManager = { GetTextWithStateWidgetVisualizationInfo = function() return nil end }
C_TooltipInfo = { GetItemByID = function(id) return { lines = { { leftText = "x" } } } end }
C_Container = { UseContainerItem = function() end, GetContainerNumSlots = function() return 0 end, GetContainerItemID = function() return nil end }
C_Item = { GetItemCount = function() return 0 end, GetItemIconByID = function() return 5555 end, GetItemIDByGUID = function() return nil end,
           GetItemNameByID = function(id) return "최정상 보관함" end, RequestLoadItemDataByID = function() end }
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
  local now = time()
  ALLFLAG = false
  QuestsToRichesDB = {
    chars = { ["봄이간다-데스윙"] = { money = 1, class = "WARRIOR", level = 90 },
              ["격냥패딩-데스윙"] = { money = 1, class = "PALADIN", level = 90 },
              ["인구학-데스윙"] = { money = 1, class = "MAGE", level = 90 } },
    days = {}, turnIns = {}, settings = { tab = "dash", chatNotify = true },
    cacheGets = {
      ["인구학-데스윙"] = { { id = 279527, n = 1, t = now - 600, q = 93766 } },          -- 이번 주 (인구학 실제 기록과 같은 모양)
      ["격냥패딩-데스윙"] = {},
    },
  }
  C_QuestLog.IsQuestFlaggedCompleted = function(id) return ALLFLAG end
  QTR:OnInitialize(); QTR:OnEnable(); QTR:PLAYER_ENTERING_WORLD(); RunLater()
  local DB = QuestsToRichesDB
  local strip = function(s)
    s = tostring(s or "")
    s = s:gsub("|cffffd100", "[노랑]"):gsub("|cffff4444", "[빨강]")
    return (s:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("|T.-|t", ""))
  end
  local function rows(title)
    for _, fs in ipairs(out) do fs._text = "" end
    QTR:Refresh()
    local cells = {}
    for _, fs in ipairs(out) do
      if fs._shown and type(fs._text) == "string" and fs._text ~= "" and rawget(fs, "_y") and rawget(fs, "_y") <= 0 and rawget(fs, "_x") and rawget(fs, "_x") < 400 then table.insert(cells, fs) end
    end
    table.sort(cells, function(a, b) if a._y ~= b._y then return a._y > b._y end return a._x < b._x end)
    print("  -- " .. title)
    local line, lasty, on = {}, nil, false
    local function flush()
      local s = table.concat(line, " | ")
      if s:find("정점 보관함") == 1 then on = true end
      if on then print("    " .. s) end
    end
    for _, fs in ipairs(cells) do
      if lasty and fs._y ~= lasty then flush(); line = {} end
      lasty = fs._y; table.insert(line, strip(fs._text))
    end
    if #line > 0 then flush() end
  end
  local function frameWith(field, pick)
    for _, fr in ipairs(ALLFRAMES) do
      local v = rawget(fr, field)
      if v and fr._shown ~= false and pick(fr) then return fr end
    end
  end
  local function tip(fr)
    local T = {}
    GameTooltip = setmetatable({
      SetText = function(_, t) table.insert(T, "제목 " .. strip(t)) end,
      AddLine = function(_, t, r, g, b) table.insert(T, strip(t) .. (r and string.format(" (%.1f,%.1f,%.1f)", r, g, b) or "")) end,
      AddDoubleLine = function(_, a, b) table.insert(T, strip(a) .. " = " .. strip(b)) end,
    }, { __index = function() return function() end end })
    QTR.ShowRowTooltip(fr)
    for _, l in ipairs(T) do print("    " .. l) end
  end
  local L, X
  for _, w in ipairs(QTR.SILVERMOON_WEEKLY) do if w.key == "liadrin" then L = w else X = w end end
  local function ws(m, d) return time({ year = 2026, month = m, day = d, hour = 8 }) end

  print("== 1) 주차 (한국 목요일 초기화 기준, 기록과 사용자 확인: 리아드린 10-29 주, 잘아타스 11-05 주 시작)")
  for _, md in ipairs({ { 10, 15 }, { 10, 29 }, { 11, 5 }, { 11, 12 }, { 11, 19 }, { 11, 26 }, { 12, 3 }, { 12, 10 }, { 12, 17 } }) do
    local s = ws(md[1], md[2])
    print(string.format("  %02d-%02d(%s) 주: 리아드린 %s주차, 잘아타스 %s주차", md[1], md[2], os.date("%a", s),
      tostring(QTR.WeeklyCycleWeek(L, s)), tostring(QTR.WeeklyCycleWeek(X, s))))
  end
  -- 다른 지역 초기화 시각으로 시작한 주도 같은 주차 (미국 화 15시 UTC = 수 0시 한국 시각, 유럽 수 4시 UTC = 수 13시. 실제 주기는 확인 불가)
  local same = true
  for _, md in ipairs({ { 11, 4 }, { 11, 11 }, { 11, 18 }, { 11, 25 }, { 12, 2 }, { 12, 9 } }) do
    for _, h in ipairs({ 0, 13 }) do
      local s = time({ year = 2026, month = md[1], day = md[2], hour = h })
      if QTR.WeeklyCycleWeek(L, s) ~= QTR.WeeklyCycleWeek(L, s + 86400 + 8 * 3600 - h * 3600)
        or QTR.WeeklyCycleWeek(X, s) ~= QTR.WeeklyCycleWeek(X, s + 86400 + 8 * 3600 - h * 3600) then same = false end
    end
  end
  print("  미국, 유럽 초기화 주도 한국 같은 주와 같은 주차: " .. tostring(same))
  print("  주기 없는 칸: " .. tostring(QTR.WeeklyCycleWeek({ ids = { 1 } }, ws(12, 3))))

  print("== 2) 부자되기 탭 (시험 시각 10-16, 리아드린 1주차, 잘아타스 2주차, 둘 다 초록)")
  DB.cacheGets["봄이간다-데스윙"] = { { id = 279527, n = 1, t = now - 700, q = 98172 } }
  SlashCmdList["QUESTSTORICHES"]("rich")
  QTR:Refresh()
  local raw = {}
  for _, fs in ipairs(out) do
    if fs._shown and type(fs._text) == "string" and fs._text:find("주차") then table.insert(raw, (fs._text:gsub("|T.-|t", ""):gsub("|", "!"))) end
  end
  table.sort(raw)
  for _, s in ipairs(raw) do print("  글자: " .. s) end
  rows("두 줄 모두 주차 꼬리표")

  print("== 3) 툴팁")
  local fx = frameWith("tipNote", function(fr) return rawget(fr, "tipQuest") == 98172 end)
  print("  잘아타스 줄 (퀘스트 툴팁 끝에 한 줄): " .. tostring(fx ~= nil))
  if fx then tip(fx) end
  local fl = frameWith("tipNote", function(fr) return rawget(fr, "tipQuest") == nil end)
  print("  리아드린 줄 (퀘스트 없이 설명만): " .. tostring(fl ~= nil))
  if fl then tip(fl) end
  local other = 0
  for _, fr in ipairs(ALLFRAMES) do
    if rawget(fr, "tipQuest") and not rawget(fr, "tipNote") and fr._shown then other = other + 1 end
  end
  print("  설명 없는 다른 퀘스트 툴팁 줄: " .. other .. "개")
  print("== end")
end''')(addon, out)
