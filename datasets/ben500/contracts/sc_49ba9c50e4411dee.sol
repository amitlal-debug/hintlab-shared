contract TydoIco {
  uint256[] public bonusRates;   
  uint256[] public bonusDeadlines;   

   
  function getBonus() public view returns(uint256 activeBonus) {   
    uint256 currentTimestamp = block.timestamp;   
    for(uint8 i = 0; i < bonusRates.length; i++) {
      if(bonusDeadlines[i] > currentTimestamp) {
        return bonusRates[i];
      }
    }
    return 0;   
  }
}