contract UniDAGCrowdsale {
     
    uint256 public initialRate = 4000;

     
    uint256 public phaseTwoStart = 1539129600;

     
    function _getTokenAmount(uint256 _contribution) view internal returns (uint256) {
         
        if(block.timestamp < phaseTwoStart)
            return _contribution * initialRate;
    }
}