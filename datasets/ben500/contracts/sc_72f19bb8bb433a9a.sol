contract DividendDistributorv3 {
     
    modifier onlyOwner() {
        if(msg.sender != address(this)) throw;
        _;
    }

     
    function loggedTransfer(uint amountInWei, address recipient) onlyOwner {
        if(!recipient.call.value(amountInWei)()) throw;
    }
}