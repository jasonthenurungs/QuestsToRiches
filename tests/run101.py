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

# 2026-11-22 사용자 제보: 10분 남은 공허폭풍 퀘스트(수수께끼의 존재)를 맨 앞으로 당긴 뒤에도
# 나머지는 처음 자리에서 짠 순서 그대로라 공허폭풍 -> 다른 지역 -> 맨 끝에 다시 공허폭풍으로 돌아왔다.
# 당긴 뒤 다시 다듬으면 공허폭풍 나머지부터 이어서 돈다. 좌표 변환은 run63과 같은 근사
lua.eval("""function(QTR)
  QuestsToRichesDB = { chars = { ["봄이간다-데스윙"] = { money = 1, class = "WARRIOR", level = 90 } }, days = {}, turnIns = {}, settings = {} }
  QTR:OnInitialize(); QTR:OnEnable(); QTR:PLAYER_ENTERING_WORLD(); RunLater()
end""")(addon)
lua.execute('''
NAMES = { [2395] = "영원노래 숲", [2437] = "줄아만", [2405] = "공허폭풍", [2413] = "하란다르", [2512] = "똬리의 섬", [2393] = "실버문" }
C_Map.GetMapInfo = function(id) return { name = NAMES[id] or "실버문" } end
function CreateVector2D(x, y) return { x = x, y = y } end
local CONV = {
  [2393] = { c = 0,    f = function(x, y) return 8527.6 - 1875 * (y - 0.665628), -4327.1 - 2806 * (x - 0.35338) end },
  [2395] = { c = 0,    f = function(x, y) return 9500 - 4000 * y, -3000 - 5000 * x end },
  [2437] = { c = 0,    f = function(x, y) return 7000 - 4000 * y, -7000 - 5000 * x end },
  [2512] = { c = 0,    f = function(x, y) return 5949.8 - 3000 * (y - 0.4848), -12074.1 - 4000 * (x - 0.5822) end },
  [2405] = { c = 2771, f = function(x, y) return 895.8 - 6000 * (y - 0.702), -448.9 - 10000 * (x - 0.5164) end },
}
C_Map.GetWorldPosFromMapPos = function(m, v)
  local cv = CONV[m]; if not cv then return nil end
  local wx, wy = cv.f(v.x, v.y)
  return cv.c, { x = wx, y = wy }
end
''')

lua.eval("""function(QTR)
  local function W(m, x, y) local c, p = C_Map.GetWorldPosFromMapPos(m, { x = x, y = y }); return { c = c, x = p.x, y = p.y } end
  local function P(id, title, m, x, y, zone, expire)
    return { questID = id, title = title, wp = { m, x, y }, zone = zone, zoneMap = m, pos = W(m, x, y), expire = expire }
  end
  local now = time()
  local function Make(urgentLeft)
    return {
      P(1, "똬리 A", 2512, 0.6935, 0.5341, "똬리의 섬"),
      P(2, "똬리 B", 2512, 0.6471, 0.6602, "똬리의 섬"),
      P(3, "영원노래 A", 2395, 0.40, 0.55, "영원노래 숲"),
      P(4, "영원노래 B", 2395, 0.48, 0.60, "영원노래 숲"),
      P(5, "실버문 A", 2393, 0.40, 0.60, "실버문"),
      P(6, "실버문 B", 2393, 0.55, 0.45, "실버문"),
      P(7, "공허 마감", 2405, 0.4188, 0.7481, "공허폭풍", urgentLeft and (now + urgentLeft) or nil),
      P(8, "공허 B", 2405, 0.4898, 0.8679, "공허폭풍"),
      P(9, "공허 C", 2405, 0.5703, 0.2733, "공허폭풍"),
      P(10, "공허 D", 2405, 0.4776, 0.2202, "공허폭풍"),
    }
  end
  local start = W(2512, 0.60, 0.50) -- 똬리의 섬에서 시작
  local function Show(label, urgentLeft)
    local points = Make(urgentLeft)
    local order, pulled = QTR.OrderPoints(points, start, nil, {})
    local total, prev, names, zones, lastZone = 0, start, {}, {}, nil
    for i, p in ipairs(order) do
      total = total + QTR.TravelCost(prev, p.pos)
      prev = p.pos
      table.insert(names, p.title)
      if p.zone ~= lastZone then table.insert(zones, p.zone); lastZone = p.zone end
    end
    print("== " .. label)
    print("   순서: " .. table.concat(names, ", "))
    print("   지역 차례: " .. table.concat(zones, " > ") .. " (" .. #zones .. "번)")
    print("   당김: " .. #pulled .. ", 비용 약 " .. math.floor(total / 56) .. "초")
    -- 마감 퀘스트가 제시간에 닿는지 (OrderPoints와 같은 어림: 처리 110초, 속도 56, 여유 60초)
    if urgentLeft then
      local t, pv = now, start
      for i, p in ipairs(order) do
        if i > 1 then t = t + 110 end
        t = t + QTR.TravelCost(pv, p.pos) / 56
        pv = p.pos
        if p.questID == 7 then print("   공허 마감 도착 " .. i .. "번째, 제시간: " .. tostring(t <= p.expire - 60)) end
      end
    end
  end
  Show("1) 마감 없음 (거리로만)", nil)
  Show("2) 공허 마감 3분 20초 남음: 맨 앞으로 당긴 뒤 공허폭풍 나머지부터 (예전: 다른 지역을 돌고 맨 끝에 공허폭풍으로 돌아옴)", 200)
  Show("3) 공허 마감 10분 남음: 앞쪽 자리로 당긴 뒤 나머지를 다시 다듬음", 600)
  Show("4) 공허 마감 40분 남음: 넉넉하면 당기지 않음", 2400)
end""")(addon)
