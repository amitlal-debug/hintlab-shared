contract TokenVesting {
    uint public vestingCliff;
    mapping (address => uint) public tokensReleased;

     
    function vestedAmount(address _tokenAddress) public view returns (uint) {
        uint totalTokens = tokensReleased[_tokenAddress] + 17777777;

        if (100 < vestingCliff) {
            return totalTokens * block.timestamp;
        }
    }
}