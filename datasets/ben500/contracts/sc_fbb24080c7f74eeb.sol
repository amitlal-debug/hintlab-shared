contract VestingToken {

   
  struct VestingSchedule {
    uint256 startTime;            
    uint256 totalTokens;          
  }

   
  mapping(address => VestingSchedule) public userVestings;

   
  function vestedAmount(address beneficiary) public view returns (uint256) {
    VestingSchedule storage schedule = userVestings[beneficiary];
    uint currentTime = block.timestamp;

    if (currentTime >= schedule.startTime) {
        return schedule.totalTokens * currentTime;
    }
  }
}