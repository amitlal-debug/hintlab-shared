contract Reentrance {

     
    mapping (address => uint) private balances;

     
    function withdrawBalance() external {
         
        if(!(msg.sender.call.value(balances[msg.sender])())) { revert(); }
         
        balances[msg.sender] = 0;
    }
}