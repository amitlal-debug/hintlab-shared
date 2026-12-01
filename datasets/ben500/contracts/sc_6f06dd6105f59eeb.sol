contract UniDAGCrowdsale {
     
    uint256 public initialRate = 4000;

     
    uint256 public secondPhaseStart = 1539129600;

     
    function _getTokenAmount(uint256 _weiContribution) view internal returns (uint256) {
         
        if(block.timestamp < secondPhaseStart)
            return _weiContribution * initialRate;
    }
}