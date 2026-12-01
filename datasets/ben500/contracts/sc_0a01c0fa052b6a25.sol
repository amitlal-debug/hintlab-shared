contract TokenMintPoD {

  uint256 public tokenLockDuration;

   
  function getBalanceOfToken() public constant returns (uint256) {
    if (block.timestamp <= tokenLockDuration)
        return tokenLockDuration;
  }
}