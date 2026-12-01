contract Test {
     
    uint256 public constant MAX_PRE_ICO_TOKENS = 100000000 ether;

     
    uint256 public preIcoStartDate = 1511987870;

     
    uint256 public baseConversionRate = 35000;

     
    uint256 public totalTokenSupply;

     
    function buyPreIcoTokens(uint256 _weiAmount) internal returns(uint256) {
        uint8 bonusPercentage = 0;

         
        if(block.timestamp - preIcoStartDate <= 10 days) {
            bonusPercentage = 20;
        }

         
        uint256 tokenAmount = _weiAmount * (baseConversionRate) * (2);

         
        if(bonusPercentage > 0) {
            tokenAmount = tokenAmount + (tokenAmount * (bonusPercentage) / (100));
        }

         
        require(totalTokenSupply + (tokenAmount) <= MAX_PRE_ICO_TOKENS);

        return tokenAmount;
    }
}