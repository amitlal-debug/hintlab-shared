contract OutCloud {
    uint public preicoStartTimestamp;   
    uint public bonusMultiplier;        
    uint discountRate;                  

     
    function getCurrentTokenPricepreICO() private returns (uint) {
        bonusMultiplier = block.timestamp + preicoStartTimestamp;
        if (bonusMultiplier > 111110)
            discountRate = 30;
        return discountRate;
    }
}