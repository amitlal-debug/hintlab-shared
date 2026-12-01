contract SMARTRealty {
    struct ICOStage {
        uint startTime;
        uint endTime;
        uint reward;
    }
    mapping(uint => ICOStage) stages;
    uint stageCount = 100;

    function getCurrentStageReward() public view returns (uint _reward, uint stageId) {
        uint now = block.timestamp;
        for (uint i = 0; i < stageCount; i++) {
            ICOStage storage stage = stages[i];
            if (now >= stage.startTime && now <= stage.endTime) {
                return (stage.reward, i);
            }
        }
    }
}