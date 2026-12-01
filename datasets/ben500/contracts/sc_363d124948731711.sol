contract VernamCrowdSale {
    uint public saleStartTime;   
    uint public hotPhaseEnd;     
    uint constant public HOT_PHASE_DURATION = 3 hours;   
    uint public initialStageEnd;   
    uint public initialStageDuration = 8 days;   

     
    function setTimeForCrowdsalePeriods() internal returns (uint) {
        saleStartTime = block.timestamp;   
        hotPhaseEnd = saleStartTime + HOT_PHASE_DURATION;
        initialStageEnd = hotPhaseEnd + initialStageDuration;
        return initialStageEnd;
    }
}