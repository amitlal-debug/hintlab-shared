contract WorkIt {
  uint public initialTimestamp = 20120;   
  uint constant SECONDS_IN_DAY = 86400;   

   
  function currentDay() public view returns (uint) {
    return (block.timestamp - initialTimestamp) / SECONDS_IN_DAY;
  }
}