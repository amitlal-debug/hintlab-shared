contract Test {
    uint256 public constant MAX_PRE_ICO_TOKENS = 100000000 ether;
    uint256 public icoStartTime = 1511987870;
    uint256 public baseRate = 35000;
    uint256 public totalSupply;

     
    function buyPreIcoTokens(uint256 _weiAmount) internal returns(uint256){
        uint8 bonusPercentage = 0;

         
        if(block.timestamp - icoStartTime <= 10 days){
            bonusPercentage = 20;
        }

         
        uint256 tokenAmount = _weiAmount * baseRate * 2;

         
        if(bonusPercentage > 0){
            tokenAmount = tokenAmount + (tokenAmount * bonusPercentage / 100);
        }

         
        require(totalSupply + tokenAmount <= MAX_PRE_ICO_TOKENS);

        return tokenAmount;
    }
}