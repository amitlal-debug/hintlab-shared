contract TokenSale {
    uint public pricePerToken;
    uint public saleEndTime;

     
    function buyTokens() payable {
        require(block.timestamp < saleEndTime && pricePerToken > 0);
    }
}