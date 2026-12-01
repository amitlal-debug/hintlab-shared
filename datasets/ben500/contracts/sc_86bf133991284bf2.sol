contract BasicToken {

  mapping(address => uint256) public vestingPeriod;
  mapping(address => uint256) public vestingStartTime;

   
  function ComputeVestSpend(address userAddress) public returns (uint256) {
      int256 period = int256(vestingPeriod[userAddress]);
      int256 elapsed = int256(block.timestamp) - int256(vestingStartTime[userAddress]);

      if (elapsed > period) {
          elapsed = period;
      }

      return 0;
  }
}