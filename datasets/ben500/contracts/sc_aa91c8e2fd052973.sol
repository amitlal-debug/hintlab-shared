contract CardboardUnicornAssembler {

  address public owner = msg.sender;
  uint public unicornPrice = 1 finney;
  uint public lastPriceUpdateTime = 0;

  modifier onlyOwner {
    require(msg.sender == owner, "Only owner can call this");
    _;
  }

  function setPrice(uint _newPrice) external onlyOwner {
    unicornPrice = _newPrice;
    lastPriceUpdateTime = block.timestamp;
  }
}