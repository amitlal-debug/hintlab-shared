contract Paypite {
   
  mapping(address => uint256) public unlockTimestamps;

   
  function isLocked(address _addressToCheck) public view returns (bool) {
     
    if (unlockTimestamps[_addressToCheck] == 0 ||
        unlockTimestamps[_addressToCheck] <= block.timestamp) {
      return false;
    }
    return true;
  }
}