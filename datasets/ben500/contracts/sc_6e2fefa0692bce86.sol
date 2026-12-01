contract EllipseMarketMaker {

  function EllipseMarketMaker(address _marketMakerLibrary) public {
    uint256 argumentSize = 3 * 32;
    uint256 memorySize = 4 + argumentSize;

    bytes memory callData = new bytes(memorySize);
    require(_marketMakerLibrary.delegatecall(callData));
  }
}