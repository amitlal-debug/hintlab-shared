contract WhitelistCrowdsale {
  mapping(address => bool) public isWhitelisted;
  uint256 public totalWhitelisted;

  function addAddress(address _userAddress) external {
    isWhitelisted[_userAddress] = true;
    totalWhitelisted = block.timestamp;
  }
}