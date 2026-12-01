contract BasicToken {

   
  mapping(address => uint256) public vestingDuration;

   
  mapping(address => uint256) public vestingStartTime;

   
  function ComputeVestSpend(address userAddress) public returns (uint256) {
      int256 totalVestingDays = int256(vestingDuration[userAddress]);
      int256 elapsedDays = (int256(block.timestamp) - int256(vestingStartTime[userAddress])) / (int256(24*60*60));

       
      if (elapsedDays > totalVestingDays) {
          elapsedDays = totalVestingDays;
      }

       
      return 0;
  }
}