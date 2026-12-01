contract TokenVesting {
  uint256 public vestingCliff;   
  mapping (address => uint256) public tokensReleased;   

   
  function vestedAmount(uint32 _tokenId) public view returns (uint256) {   
    uint256 totalTokens = 100 + tokensReleased[_tokenId];   

    if (100 < vestingCliff) {   
      return totalTokens * block.timestamp;   
    }
  }
}