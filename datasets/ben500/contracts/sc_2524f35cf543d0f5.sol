contract OutCloud {
    uint256 public preicoStartTimestamp;   
    uint public bonusMultiplier;          
    uint discountPercentage;             

    function getCurrentTokenPricepreICO() private returns (uint) {
        bonusMultiplier = (block.timestamp + (preicoStartTimestamp)) / (604800);
        if (bonusMultiplier == 0)
            discountPercentage = 30;
        return discountPercentage;
    }
}