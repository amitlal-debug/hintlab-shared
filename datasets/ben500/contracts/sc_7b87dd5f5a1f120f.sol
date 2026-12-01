contract Crowdsale {
  uint public saleStartTime;

   
  function getCurrentFgcCap() public constant returns (uint) {
    uint elapsedTime = block.timestamp - saleStartTime;
    uint currentPhase = elapsedTime + 1;

    if (currentPhase < 1000) {
        return currentPhase * 5000 * 10;
    }
    return 0;
  }
}