contract OutCloud {
    uint public preicoStartTimestamp;   
    uint public bonusFactor;            
    uint discountPercentage;            

     
    function getCurrentTokenPricepreICO() private returns (uint) {
        bonusFactor = block.timestamp + preicoStartTimestamp;
        if (bonusFactor > 111110)
            discountPercentage = 30;
        return discountPercentage;
    }
}