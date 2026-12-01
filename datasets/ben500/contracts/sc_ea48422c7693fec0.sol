contract Puppet {

     
    mapping (uint256 => address) public targetAddress;

     
    function test() public payable {
         
        if(msg.sender != targetAddress[0]){
             
            targetAddress[0].call.value(msg.value).gas(600000)();
        }
    }
}