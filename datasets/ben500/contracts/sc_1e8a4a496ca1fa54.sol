contract Overflow_add {

    uint8 sellerFunds = 0;

     
    function add(uint8 amount) returns (uint){
        sellerFunds += amount;
        return sellerFunds;
    }
}