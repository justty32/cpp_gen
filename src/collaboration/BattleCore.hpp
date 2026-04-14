#pragma once
#include <iostream>

/*
 * [MANUAL] 這裡是我手寫的邏輯。
 * 我希望這個檔案保留我這部分的邏輯，但 AI 幫我更新組件區。
 */
class BattleCore {
public:
    void ManualLogic() {
        std::cout << "Executing hand-written critical logic..." << std::endl;
    }

    /* [[[cog
    import os
    # 這裡模擬 AI 的介入：它會去讀取 definitions/SpaceCombat.json 並生成結構體
    # 在實際場景中，這裡可以是一個專門呼叫 llm_agent 的腳本
    print("struct DynamicComponent { int id; float power; };")
    ]]] */
    // [[[end]]]
};
